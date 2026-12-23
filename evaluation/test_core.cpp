#include "../core/Recommender.h"
#include <cassert>
#include <cmath>
#include <iostream>

int main() {
    MyVector<Interaction> rows;
    rows.push_back(Interaction("x", "a", 1, 0, 0, 0));
    rows.push_back(Interaction("x", "a", 2, 0, 0, 0));
    rows.push_back(Interaction("x", "b", 1, 1, 1, 1));
    rows.push_back(Interaction("y", "a", 1, 0, 0, 0));
    rows.push_back(Interaction("y", "c", 1, 0, 0, 0));
    rows.push_back(Interaction("z", "b", 1, 0, 0, 0));
    rows.push_back(Interaction("z", "c", 1, 0, 0, 0));

    RatingMatrix rm;
    rm.buildMatrix(rows);
    assert(rm.get("x", "a") == 2 && rm.get("x", "b") == 11);
    SimilarityMatrix sm;
    sm.build(rm);
    MyVector<Item> catalog;
    Recommender engine(rm, sm, catalog);
    auto top = engine.forUser("x", 10);
    assert(top.size() == 1 && top[0].first == "c");
    double ac = 1 / std::sqrt(10.0), bc = 1 / std::sqrt(244.0);
    assert(std::abs(top[0].second - (2 * ac + 11 * bc) / (ac + bc)) < 1e-10);
    auto cold = engine.forUser("new", 1);
    assert(cold.size() == 1 && cold[0].first == "b");
    std::cout << "Core checks passed\n";
}
