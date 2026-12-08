"""Crée un compte de démonstration avec des données d'exemple.
Utilisation :  python donnees_demo.py
Compte créé : demo@hercycle.fr / Demo1234"""
import sqlite3
from datetime import date, timedelta

from werkzeug.security import generate_password_hash

import config
from app import init_db

init_db()
db = sqlite3.connect(config.DATABASE)
db.execute("PRAGMA foreign_keys = ON")
db.execute("DELETE FROM Utilisateur WHERE email = 'demo@hercycle.fr'")
uid = db.execute("INSERT INTO Utilisateur (nom, email, motDePasse) VALUES (?, ?, ?)",
                 ("Utilisatrice Démo", "demo@hercycle.fr", generate_password_hash("Demo1234"))).lastrowid

longueurs = [28, 30, 27, 29, 28]          # écarts entre les débuts de règles
durees = [5, 4, 5, 6, 5, 4]
debut = date.today() - timedelta(days=sum(longueurs) + 10)
ids = []
for i, d in enumerate(durees):
    fin = debut + timedelta(days=d - 1)
    cur = db.execute("INSERT INTO Cycle (idUtilisateur, dateDebut, dateFin, duree) VALUES (?, ?, ?, ?)",
                     (uid, debut.isoformat(), fin.isoformat(), d))
    ids.append((cur.lastrowid, debut))
    if i < len(longueurs):
        debut += timedelta(days=longueurs[i])

exemples = [("Crampes", "Forte", 0), ("Fatigue", "Modérée", 1), ("Maux de tête", "Légère", 2),
            ("Crampes", "Modérée", 0), ("Ballonnements", "Légère", -2), ("Irritabilité", "Modérée", -3)]
for i, (idc, d0) in enumerate(ids):
    for nom, intensite, decalage in exemples[: 3 + i % 3]:
        jour = d0 + timedelta(days=max(decalage, 0))
        if jour <= date.today():
            db.execute("INSERT INTO Symptome (idUtilisateur, idCycle, nom, intensite, dateSymptome, description) "
                       "VALUES (?, ?, ?, ?, ?, '')", (uid, idc, nom, intensite, jour.isoformat()))
db.commit()
db.close()
print("Compte de démonstration créé : demo@hercycle.fr / Demo1234")
