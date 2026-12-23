"""Offline top-10 evaluation. Only the Python standard library is required."""
import csv
import json
import math
import random
from collections import Counter, defaultdict
from heapq import nsmallest
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "dataset"
K = 10
SEED = 42


def rows(name):
    with (DATA / (name + ".csv")).open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def load():
    users = {r["user_id"] for r in rows("users")}
    items = {r["item_id"] for r in rows("items")}
    stats = Counter(users=len(users), items=len(items))
    pairs = {}
    for r in rows("interactions"):
        stats["rows"] += 1
        u, i = r["user_id"], r["item_id"]
        if u not in users or i not in items:
            stats["unknown_rows"] += 1
            continue
        # Match RatingMatrix::buildMatrix: the last record replaces earlier ones.
        stats["overwritten"] += (u, i) in pairs
        c, a, p = (int(r[k]) for k in ("click", "add_cart", "purchase"))
        pairs[u, i] = (c + 2*a + 5*p + 3*float(r["rating"]), p > 0)
    history = defaultdict(dict)
    for (u, i), (score, purchased) in pairs.items():
        if score > 0:
            history[u][i] = (score, purchased)
        else:
            stats["nonpositive"] += 1
    stats["active_users"] = len(history)
    stats["pairs"] = sum(map(len, history.values()))
    stats["sparsity"] = 1 - stats["pairs"] / (len(users) * len(items))
    return history, stats


def split(history, seed=SEED):
    rng = random.Random(seed)
    train, valid, test = {}, {}, {}
    for u in sorted(history):
        row = history[u]
        buys = sorted(i for i, (_, purchased) in row.items() if purchased)
        hidden = set()
        if len(buys) >= 3:
            n = max(1, len(buys) // 5)
            picks = rng.sample(buys, 2*n)
            valid[u], test[u] = set(picks[:n]), set(picks[n:])
            hidden = set(picks)
        train[u] = {i: score for i, (score, _) in row.items() if i not in hidden}
    return train, valid, test


def transpose(matrix):
    index = defaultdict(dict)
    for key, row in matrix.items():
        for other, value in row.items():
            index[other][key] = value
    return index


def normalize(matrix):
    for row in matrix.values():
        norm = math.sqrt(sum(x*x for x in row.values()))
        for k in row:
            row[k] /= norm


def cosine_neighbors(row, index):
    sims = defaultdict(float)
    for feature, value in row.items():
        for other, weight in index[feature].items():
            sims[other] += value * weight
    return sims


def rank(scores, seen, limit=K):
    candidates = (key for key in scores if key not in seen)
    return nsmallest(limit, candidates, key=lambda k: (-scores[k], k))


def weighted_mean(neighbors, values, seen):
    total, weights = defaultdict(float), defaultdict(float)
    for key, sim in neighbors.items():
        for i, score in values[key].items():
            if i not in seen:
                total[i] += sim * score
                weights[i] += abs(sim)
    return {i: total[i] / weights[i] for i in total}


def item_scores(seen, similarities):
    total, weights = defaultdict(float), defaultdict(float)
    for i, score in seen.items():
        for j, sim in similarities[i].items():
            if j not in seen and sim:
                total[j] += sim * score
                weights[j] += abs(sim)
    return {j: total[j]/weights[j] for j in total}


def metrics(top, truth, k=K):
    if not truth or k < 1:
        raise ValueError("Expected a nonempty target and positive cutoff")
    hits = [j for j, i in enumerate(top[:k]) if i in truth]
    dcg = lambda positions: sum(1 / math.log2(j + 2) for j in positions)
    return (len(hits)/k, len(hits)/len(truth),
            dcg(hits)/dcg(range(min(k, len(truth)))))


def evaluate(train, valid, test):
    items = transpose(train)
    popular = {i: sum(row.values()) for i, row in items.items()}
    normalize(items)
    inverted = transpose(items)
    similarities = {i: cosine_neighbors(row, inverted) for i, row in items.items()}
    users = {u: row.copy() for u, row in train.items()}
    normalize(users)
    index = transpose(users)
    totals = defaultdict(Counter)
    for u in sorted(test):
        seen = train[u]
        sims = cosine_neighbors(users[u], index)
        sims.pop(u, None)
        nearest = {v: sims[v] for v in rank(sims, (), 40)}
        predictions = {
            "Most Popular": rank(popular, seen),
            "User-based CF": rank(weighted_mean(nearest, train, seen), seen),
            # Item similarities are symmetric. Each seen item votes for its neighbors.
            "Item-based CF": rank(item_scores(seen, similarities), seen),
        }
        for model, top in predictions.items():
            for part, targets in (("validation", valid), ("test", test)):
                totals[part, model].update(dict(zip(
                    ("precision", "recall", "ndcg"), metrics(top, targets[u]))))
    return [{"split": part, "model": model,
             **{key: round(value/len(test), 8) for key, value in sums.items()}}
            for (part, model), sums in sorted(totals.items())]


if __name__ == "__main__":
    history, stats = load()
    train, valid, test = split(history)
    stats.update(evaluated_users=len(test), train=sum(map(len, train.values())),
                 validation=sum(map(len, valid.values())), test=sum(map(len, test.values())))
    print(json.dumps(stats, indent=2), flush=True)
    results = evaluate(train, valid, test)
    report = dict(seed=SEED, k=K, data=stats, results=results)
    (HERE / "results.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf8")
    print(*results, sep="\n")
