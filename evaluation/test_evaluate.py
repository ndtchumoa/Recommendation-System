import math
import unittest
from evaluate import (cosine_neighbors, evaluate, item_scores, load, metrics,
                      normalize, rank, split, transpose)


class RankingTests(unittest.TestCase):
    def test_split(self):
        history, stats = load()
        train, valid, test = split(history)
        self.assertEqual(stats["rows"], stats["pairs"] + stats["unknown_rows"]
                         + stats["overwritten"] + stats["nonpositive"])
        self.assertEqual(set(valid), set(test))
        self.assertEqual((train, valid, test), split(history))
        for u, row in history.items():
            a, b = valid.get(u, set()), test.get(u, set())
            self.assertFalse(a & b or (a | b) & train[u].keys())
            self.assertEqual(train[u].keys() | a | b, row.keys())
            self.assertTrue(all(row[i][1] for i in a | b))
            if u in valid:
                self.assertTrue(any(row[i][1] for i in train[u]))

    def test_same_example_as_cpp(self):
        train = {"x": {"a": 2, "b": 11}, "y": {"a": 1, "c": 1}, "z": {"b": 1, "c": 1}}
        items = transpose(train)
        normalize(items)
        index = transpose(items)
        sims = {i: cosine_neighbors(row, index) for i, row in items.items()}
        scores = item_scores(train["x"], sims)
        self.assertEqual(list(scores), ["c"])
        ac, bc = 1/math.sqrt(10), 1/math.sqrt(244)
        self.assertAlmostEqual(scores["c"], (2*ac + 11*bc)/(ac + bc))

    def test_metrics(self):
        p, r, n = metrics(["a", "b"], {"b", "c"}, 2)
        self.assertEqual((p, r), (.5, .5))
        self.assertAlmostEqual(n, 1/(math.log2(3) + 1))
        self.assertEqual(metrics([], {"x"}), (0, 0, 0))
        self.assertEqual(metrics(["x"], {"x"}), (.1, 1, 1))

    def test_ties_and_exclusion(self):
        self.assertEqual(rank({"z": 1, "b": 2, "a": 2}, {"z"}), ["a", "b"])

    def test_training_only(self):
        train = {"u": {"a": 2}, "v": {"a": 3, "b": 1}}
        results = evaluate(train, {"u": {"b"}}, {"u": {"unseen"}})
        self.assertEqual(len(results), 6)
        for row in results:
            self.assertEqual(row["recall"], int(row["split"] == "validation"))


if __name__ == "__main__":
    unittest.main()
