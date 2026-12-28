"""Small checks on the scoring rules. Run: .venv/bin/python test_score.py"""
import csv, collections
from collect import ROOT, sample
from score import MISSING, NA, FOUND, EDITION, featured, norm, pick, wilson

assert norm("JAY‐Z") == norm("Jay-Z") == "jayz" and norm("Beyoncé") == "beyonce" and norm("RÜFÜS DU SOL") == "rufusdusol"
assert norm("Шостакович") and norm("Шостакович") != norm("Прокофьев")  # names in other alphabets must survive
assert pick(["a"], ["b"])["status"] == FOUND and pick([], ["b"])["status"] == EDITION and pick([])["status"] == MISSING
assert featured({"featured": ""}, ["x"])["status"] == NA
assert featured({"featured": "André 3000; Future"}, ["Killer Mike", "André 3000"])["status"] == MISSING  # one of two is not enough
low, high = wilson(5, 10)
assert abs(low - 0.2366) < 1e-3 and abs(high - 0.7634) < 1e-3  # published textbook value for 5 of 10
rows = sample()
assert len({r["track_id"] for r in rows}) == 50 and set(collections.Counter(r["genre"] for r in rows).values()) == {10}
key = list(csv.DictReader(open(ROOT / "data/answer_key.csv", encoding="utf-8")))
assert {k["track_id"] for k in key} <= {r["track_id"] for r in rows}
print("All scoring checks passed.")
