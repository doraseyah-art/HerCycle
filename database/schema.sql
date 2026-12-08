-- Schéma de la base de données HerCycle (conforme au diagramme de classes)
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS Utilisateur (
    idUtilisateur   INTEGER PRIMARY KEY AUTOINCREMENT,
    nom             TEXT NOT NULL CHECK (length(nom) BETWEEN 2 AND 60),
    email           TEXT NOT NULL UNIQUE,
    motDePasse      TEXT NOT NULL,                       -- mot de passe haché
    dateInscription TEXT NOT NULL DEFAULT (date('now'))
);

CREATE TABLE IF NOT EXISTS Cycle (
    idCycle        INTEGER PRIMARY KEY AUTOINCREMENT,
    idUtilisateur  INTEGER NOT NULL
                   REFERENCES Utilisateur(idUtilisateur) ON DELETE CASCADE,
    dateDebut      TEXT NOT NULL,                        -- AAAA-MM-JJ
    dateFin        TEXT,
    duree          INTEGER CHECK (duree IS NULL OR duree BETWEEN 1 AND 15),
    UNIQUE (idUtilisateur, dateDebut)
);

CREATE TABLE IF NOT EXISTS Symptome (
    idSymptome     INTEGER PRIMARY KEY AUTOINCREMENT,
    idUtilisateur  INTEGER NOT NULL
                   REFERENCES Utilisateur(idUtilisateur) ON DELETE CASCADE,
    idCycle        INTEGER
                   REFERENCES Cycle(idCycle) ON DELETE SET NULL,   -- 0..1
    nom            TEXT NOT NULL CHECK (length(nom) BETWEEN 2 AND 60),
    intensite      TEXT NOT NULL CHECK (intensite IN ('Légère', 'Modérée', 'Forte')),
    dateSymptome   TEXT NOT NULL,
    description    TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS Article (
    idArticle  INTEGER PRIMARY KEY AUTOINCREMENT,
    titre      TEXT NOT NULL,
    contenu    TEXT NOT NULL,
    categorie  TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_cycle_user    ON Cycle(idUtilisateur, dateDebut);
CREATE INDEX IF NOT EXISTS idx_symptome_user ON Symptome(idUtilisateur, dateSymptome);
