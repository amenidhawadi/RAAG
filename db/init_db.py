"""Crée et alimente db/univ.db avec des données fictives reproductibles."""
import random
import sqlite3
from pathlib import Path

ROOT = Path(__file__).parent


def main():
    random.seed(42)
    con = sqlite3.connect(ROOT / "univ.db")
    con.execute("PRAGMA foreign_keys = ON")
    con.executescript((ROOT / "schema.sql").read_text(encoding="utf-8"))
    con.executemany("INSERT INTO enseignants VALUES (?,?,?)", [
        (1, "A. Ben Salah", "Informatique"),
        (2, "M. Trabelsi", "Informatique"),
        (3, "S. Gharbi", "Mathématiques")])
    con.executemany("INSERT INTO cours VALUES (?,?,?,?,?)", [
        (1, "Machine Learning", 1, 4, 1),
        (2, "Agentic IA", 1, 3, 2),
        (3, "Big Data", 2, 3, 2),
        (4, "Statistiques", 1, 2, 3)])
    rows = [(f"Etudiant{i:02d}", c, round(random.uniform(6, 19), 2))
            for i in range(1, 31) for c in random.sample([1, 2, 3, 4], 3)]
    con.executemany(
        "INSERT INTO inscriptions (etudiant, cours_id, note) VALUES (?,?,?)", rows)
    con.commit()
    con.close()
    print(f"Base créée : {ROOT / 'univ.db'} ({len(rows)} inscriptions)")


if __name__ == "__main__":
    main()
