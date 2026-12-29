DROP TABLE IF EXISTS inscriptions;
DROP TABLE IF EXISTS cours;
DROP TABLE IF EXISTS enseignants;

CREATE TABLE enseignants (
  id INTEGER PRIMARY KEY,
  nom TEXT NOT NULL,
  departement TEXT NOT NULL
);
CREATE TABLE cours (
  id INTEGER PRIMARY KEY,
  titre TEXT NOT NULL,
  semestre INTEGER NOT NULL CHECK (semestre IN (1,2)),
  credits INTEGER NOT NULL,
  enseignant_id INTEGER NOT NULL REFERENCES enseignants(id)
);
CREATE TABLE inscriptions (
  id INTEGER PRIMARY KEY,
  etudiant TEXT NOT NULL,
  cours_id INTEGER NOT NULL REFERENCES cours(id),
  note REAL NOT NULL CHECK (note BETWEEN 0 AND 20)
);
