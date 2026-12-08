"""HerCycle — application web de suivi du cycle menstruel (Flask + SQLite)."""
import os
import re
import secrets
import sqlite3
from collections import Counter
from datetime import date, timedelta
from functools import wraps
from urllib.parse import urlparse

from flask import (Flask, abort, flash, g, jsonify, redirect, render_template,
                   request, session, url_for)
from werkzeug.security import check_password_hash, generate_password_hash

import config
from seed_articles import ARTICLES

app = Flask(__name__)
app.config.from_object(config)

MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet",
        "août", "septembre", "octobre", "novembre", "décembre"]
INTENSITES = ["Légère", "Modérée", "Forte"]
SYMPTOMES_COURANTS = ["Crampes", "Maux de tête", "Fatigue", "Ballonnements",
                      "Douleurs lombaires", "Tension des seins", "Nausées",
                      "Irritabilité", "Acné", "Troubles du sommeil",
                      "Envies alimentaires", "Changements d'humeur"]
EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


# --------------------------------------------------------------------------
# Base de données
# --------------------------------------------------------------------------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(config.DATABASE)
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


@app.teardown_appcontext
def fermer_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    """Crée les tables et insère les articles au premier lancement."""
    os.makedirs(os.path.dirname(config.DATABASE), exist_ok=True)
    db = sqlite3.connect(config.DATABASE)
    with open(config.SCHEMA, encoding="utf-8") as f:
        db.executescript(f.read())
    if db.execute("SELECT COUNT(*) FROM Article").fetchone()[0] == 0:
        db.executemany(
            "INSERT INTO Article (titre, contenu, categorie) VALUES (?, ?, ?)", ARTICLES)
    db.commit()
    db.close()


init_db()


# --------------------------------------------------------------------------
# Utilitaires : dates, sécurité, session
# --------------------------------------------------------------------------
def en_date(valeur):
    try:
        return date.fromisoformat(valeur)
    except (TypeError, ValueError):
        return None


@app.template_filter("date_fr")
def date_fr(valeur):
    d = valeur if isinstance(valeur, date) else en_date(valeur)
    if not d:
        return "—"
    return f"{'1er' if d.day == 1 else d.day} {MOIS[d.month - 1]} {d.year}"


@app.template_filter("paragraphes")
def paragraphes(texte):
    """Découpe le contenu d'un article en blocs (titre, liste, paragraphe)."""
    blocs = []
    for bloc in re.split(r"\n\s*\n", texte.strip()):
        lignes = bloc.strip().split("\n")
        if lignes[0].startswith("## "):
            blocs.append(("titre", lignes[0][3:]))
            lignes = lignes[1:]
        if lignes and all(l.startswith("- ") for l in lignes):
            blocs.append(("liste", [l[2:] for l in lignes]))
        elif lignes:
            blocs.append(("texte", " ".join(lignes)))
    return blocs


@app.before_request
def charger_utilisateur():
    g.user = None
    uid = session.get("uid")
    if uid:
        g.user = get_db().execute(
            "SELECT * FROM Utilisateur WHERE idUtilisateur = ?", (uid,)).fetchone()
        if g.user is None:
            session.clear()


@app.before_request
def verifier_csrf():
    if request.method == "POST":
        jeton = session.get("csrf")
        if not jeton or not secrets.compare_digest(jeton, request.form.get("csrf_token", "")):
            abort(400)


@app.context_processor
def injecter_globaux():
    def csrf_token():
        if "csrf" not in session:
            session["csrf"] = secrets.token_hex(16)
        return session["csrf"]
    return {"csrf_token": csrf_token, "aujourdhui": date.today().isoformat(),
            "INTENSITES": INTENSITES}


def connexion_requise(vue):
    @wraps(vue)
    def enveloppe(*args, **kwargs):
        if g.user is None:
            flash("Veuillez vous connecter pour accéder à cette page.", "warning")
            return redirect(url_for("connexion", suite=request.path))
        return vue(*args, **kwargs)
    return enveloppe


def url_sure(cible):
    """N'accepte que les redirections internes (évite les redirections ouvertes)."""
    if cible and cible.startswith("/") and not cible.startswith("//") and not urlparse(cible).netloc:
        return cible
    return url_for("tableau_de_bord")


@app.errorhandler(400)
def erreur_400(_e):
    return render_template("erreur.html", code=400,
                           message="Requête invalide ou session expirée. Actualisez la page puis réessayez."), 400


@app.errorhandler(404)
def erreur_404(_e):
    return render_template("erreur.html", code=404,
                           message="La page demandée est introuvable."), 404


# --------------------------------------------------------------------------
# Logique métier : analyse des cycles
# --------------------------------------------------------------------------
def cycles_de(uid, ordre="ASC"):
    return get_db().execute(
        f"SELECT * FROM Cycle WHERE idUtilisateur = ? ORDER BY dateDebut {ordre}",
        (uid,)).fetchall()


def analyser_cycles(uid):
    """Calcule durée moyenne du cycle, durée moyenne des règles et prochaine estimation."""
    lignes = cycles_de(uid)
    debuts = [en_date(c["dateDebut"]) for c in lignes]
    longueurs = [(debuts[i], (debuts[i + 1] - debuts[i]).days) for i in range(len(debuts) - 1)]
    valides = [l for _, l in longueurs if 15 <= l <= 90]
    moy_cycle = round(sum(valides) / len(valides)) if valides else None
    durees = [c["duree"] for c in lignes if c["duree"]]
    moy_duree = round(sum(durees) / len(durees)) if durees else None
    prediction = None
    if debuts:
        debut = debuts[-1] + timedelta(days=moy_cycle or 28)
        fin = debut + timedelta(days=(moy_duree or 5) - 1)
        prediction = {"debut": debut, "fin": fin,
                      "jours": (debut - date.today()).days,
                      "par_defaut": moy_cycle is None}
    return {"lignes": lignes, "longueurs": longueurs, "moy_cycle": moy_cycle,
            "moy_duree": moy_duree, "prediction": prediction}


def valider_cycle(form, uid, id_exclu=None):
    erreurs = []
    debut, fin = en_date(form.get("dateDebut")), en_date(form.get("dateFin") or None)
    if not debut:
        erreurs.append("La date de début des règles est obligatoire.")
    elif debut > date.today():
        erreurs.append("La date de début ne peut pas être dans le futur.")
    if form.get("dateFin") and not fin:
        erreurs.append("La date de fin n'est pas valide.")
    duree = None
    if debut and fin:
        if fin < debut:
            erreurs.append("La date de fin doit être postérieure ou égale à la date de début.")
        elif fin > date.today():
            erreurs.append("La date de fin ne peut pas être dans le futur.")
        else:
            duree = (fin - debut).days + 1
            if duree > 15:
                erreurs.append("La durée des règles ne peut pas dépasser 15 jours.")
    if debut and not erreurs:
        fin_effective = fin or debut
        for c in cycles_de(uid):
            if c["idCycle"] == id_exclu:
                continue
            autre_debut = en_date(c["dateDebut"])
            autre_fin = en_date(c["dateFin"]) or autre_debut
            if debut <= autre_fin and autre_debut <= fin_effective:
                erreurs.append("Cette période chevauche un cycle déjà enregistré "
                               f"(début le {date_fr(autre_debut)}).")
                break
    return erreurs, debut, fin, duree


def valider_symptome(form, uid):
    erreurs = []
    nom = " ".join(form.get("nom", "").split())
    description = form.get("description", "").strip()
    jour = en_date(form.get("dateSymptome"))
    intensite = form.get("intensite", "")
    id_cycle = form.get("idCycle") or None
    if not 2 <= len(nom) <= 60:
        erreurs.append("Le nom du symptôme doit contenir entre 2 et 60 caractères.")
    if intensite not in INTENSITES:
        erreurs.append("Veuillez choisir une intensité : légère, modérée ou forte.")
    if not jour:
        erreurs.append("La date du symptôme est obligatoire.")
    elif jour > date.today():
        erreurs.append("La date du symptôme ne peut pas être dans le futur.")
    if len(description) > 300:
        erreurs.append("La description ne peut pas dépasser 300 caractères.")
    if id_cycle:
        ok = get_db().execute("SELECT 1 FROM Cycle WHERE idCycle = ? AND idUtilisateur = ?",
                              (id_cycle, uid)).fetchone() if id_cycle.isdigit() else None
        if not ok:
            erreurs.append("Le cycle sélectionné est invalide.")
    return erreurs, nom, intensite, jour, description, id_cycle


def valider_mot_de_passe(mdp):
    if len(mdp) < 8 or not re.search(r"[A-Za-z]", mdp) or not re.search(r"\d", mdp):
        return "Le mot de passe doit contenir au moins 8 caractères, dont une lettre et un chiffre."
    return None


# --------------------------------------------------------------------------
# Pages publiques
# --------------------------------------------------------------------------
@app.route("/")
def accueil():
    return render_template("accueil.html")


@app.route("/a-propos")
def a_propos():
    return render_template("a_propos.html")


@app.route("/guide")
def guide():
    categorie = request.args.get("categorie", "")
    db = get_db()
    categories = [r[0] for r in db.execute("SELECT DISTINCT categorie FROM Article ORDER BY categorie")]
    if categorie in categories:
        articles = db.execute("SELECT * FROM Article WHERE categorie = ? ORDER BY idArticle", (categorie,)).fetchall()
    else:
        categorie = ""
        articles = db.execute("SELECT * FROM Article ORDER BY idArticle").fetchall()
    return render_template("guide.html", articles=articles, categories=categories, categorie=categorie)


@app.route("/guide/<int:id_article>")
def article(id_article):
    art = get_db().execute("SELECT * FROM Article WHERE idArticle = ?", (id_article,)).fetchone()
    if art is None:
        abort(404)
    autres = get_db().execute("SELECT * FROM Article WHERE idArticle != ? ORDER BY RANDOM() LIMIT 3",
                              (id_article,)).fetchall()
    return render_template("article.html", art=art, autres=autres)


@app.route("/quiz")
def quiz():
    return render_template("quiz.html")


# --------------------------------------------------------------------------
# Authentification
# --------------------------------------------------------------------------
@app.route("/inscription", methods=["GET", "POST"])
def inscription():
    if g.user:
        return redirect(url_for("tableau_de_bord"))
    erreurs, valeurs = [], {}
    if request.method == "POST":
        nom = " ".join(request.form.get("nom", "").split())
        email = request.form.get("email", "").strip().lower()
        mdp, confirmation = request.form.get("motDePasse", ""), request.form.get("confirmation", "")
        valeurs = {"nom": nom, "email": email}
        if not 2 <= len(nom) <= 60:
            erreurs.append("Le nom doit contenir entre 2 et 60 caractères.")
        if not EMAIL_RE.match(email):
            erreurs.append("L'adresse e-mail n'est pas valide.")
        err_mdp = valider_mot_de_passe(mdp)
        if err_mdp:
            erreurs.append(err_mdp)
        elif mdp != confirmation:
            erreurs.append("Les deux mots de passe ne correspondent pas.")
        if not erreurs:
            db = get_db()
            if db.execute("SELECT 1 FROM Utilisateur WHERE email = ?", (email,)).fetchone():
                erreurs.append("Un compte existe déjà avec cette adresse e-mail.")
            else:
                cur = db.execute(
                    "INSERT INTO Utilisateur (nom, email, motDePasse) VALUES (?, ?, ?)",
                    (nom, email, generate_password_hash(mdp)))
                db.commit()
                session.clear()
                session["uid"] = cur.lastrowid
                session.permanent = True
                flash(f"Bienvenue sur HerCycle, {nom} ! Votre compte a bien été créé.", "success")
                return redirect(url_for("tableau_de_bord"))
    return render_template("inscription.html", erreurs=erreurs, valeurs=valeurs)


@app.route("/connexion", methods=["GET", "POST"])
def connexion():
    if g.user:
        return redirect(url_for("tableau_de_bord"))
    erreurs, email = [], ""
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        user = get_db().execute("SELECT * FROM Utilisateur WHERE email = ?", (email,)).fetchone()
        if user and check_password_hash(user["motDePasse"], request.form.get("motDePasse", "")):
            session.clear()
            session["uid"] = user["idUtilisateur"]
            session.permanent = True
            flash(f"Content de vous revoir, {user['nom']} !", "success")
            return redirect(url_sure(request.args.get("suite")))
        erreurs.append("Adresse e-mail ou mot de passe incorrect.")
    return render_template("connexion.html", erreurs=erreurs, email=email)


@app.route("/deconnexion", methods=["POST"])
def deconnexion():
    session.clear()
    flash("Vous avez été déconnectée. À bientôt !", "info")
    return redirect(url_for("accueil"))


# --------------------------------------------------------------------------
# Tableau de bord
# --------------------------------------------------------------------------
PHASES = {
    "menstruelle": ("Phase menstruelle", "bi-droplet-half",
                    "Les règles sont en cours. Repos, chaleur et hydratation peuvent aider à soulager les inconforts."),
    "folliculaire": ("Phase folliculaire", "bi-brightness-high",
                     "Les œstrogènes augmentent et la muqueuse de l'utérus s'épaissit. L'énergie est souvent meilleure."),
    "ovulation": ("Période d'ovulation estimée", "bi-flower1",
                  "Une hausse de l'hormone LH provoque la libération d'un ovocyte, vers le milieu du cycle."),
    "lutéale": ("Phase lutéale", "bi-moon-stars",
                "La progestérone augmente. Des symptômes prémenstruels (fatigue, irritabilité) peuvent apparaître."),
}


def phase_du_cycle(jour, moy_cycle, moy_duree):
    """Phase estimée (indicative) d'après le jour du cycle ; None si le cycle estimé est dépassé."""
    longueur, duree = moy_cycle or 28, moy_duree or 5
    if jour is None or jour < 1 or jour > longueur:
        return None
    ovulation = longueur - 14
    if jour <= duree:
        cle = "menstruelle"
    elif jour < ovulation - 1:
        cle = "folliculaire"
    elif jour <= ovulation + 1:
        cle = "ovulation"
    else:
        cle = "lutéale"
    return {"cle": cle, "titre": PHASES[cle][0], "icone": PHASES[cle][1], "texte": PHASES[cle][2]}


@app.route("/tableau-de-bord")
@connexion_requise
def tableau_de_bord():
    uid, db = g.user["idUtilisateur"], get_db()
    analyse = analyser_cycles(uid)
    dernier = analyse["lignes"][-1] if analyse["lignes"] else None
    symptomes = db.execute(
        "SELECT * FROM Symptome WHERE idUtilisateur = ? ORDER BY dateSymptome DESC, idSymptome DESC LIMIT 5",
        (uid,)).fetchall()
    nb_symptomes = db.execute("SELECT COUNT(*) FROM Symptome WHERE idUtilisateur = ?", (uid,)).fetchone()[0]
    jour_cycle = None
    if dernier:
        jour_cycle = (date.today() - en_date(dernier["dateDebut"])).days + 1
    phase = phase_du_cycle(jour_cycle, analyse["moy_cycle"], analyse["moy_duree"])
    longueur = analyse["moy_cycle"] or 28
    progression = min(max(jour_cycle or 0, 0) / longueur, 1) if jour_cycle else 0
    return render_template("tableau_de_bord.html", analyse=analyse, dernier=dernier,
                           symptomes=symptomes, nb_symptomes=nb_symptomes, jour_cycle=jour_cycle,
                           phase=phase, progression=progression, longueur=longueur)


# --------------------------------------------------------------------------
# Suivi menstruel (CRUD des cycles)
# --------------------------------------------------------------------------
@app.route("/cycles", methods=["GET", "POST"])
@connexion_requise
def cycles():
    uid = g.user["idUtilisateur"]
    erreurs = []
    if request.method == "POST":
        erreurs, debut, fin, duree = valider_cycle(request.form, uid)
        if not erreurs:
            get_db().execute(
                "INSERT INTO Cycle (idUtilisateur, dateDebut, dateFin, duree) VALUES (?, ?, ?, ?)",
                (uid, debut.isoformat(), fin.isoformat() if fin else None, duree))
            get_db().commit()
            flash("Le cycle a bien été enregistré.", "success")
            return redirect(url_for("cycles"))
    analyse = analyser_cycles(uid)
    historique = list(reversed(analyse["lignes"]))
    longueur_par_debut = {d.isoformat(): l for d, l in analyse["longueurs"]}
    return render_template("cycles.html", analyse=analyse, historique=historique,
                           longueur_par_debut=longueur_par_debut,
                           erreurs=erreurs,
                           valeurs=request.form if request.method == "POST" else
                           {"dateDebut": request.args.get("dateDebut", "")})


@app.route("/cycles/<int:id_cycle>/modifier", methods=["GET", "POST"])
@connexion_requise
def modifier_cycle(id_cycle):
    uid = g.user["idUtilisateur"]
    cycle = get_db().execute("SELECT * FROM Cycle WHERE idCycle = ? AND idUtilisateur = ?",
                             (id_cycle, uid)).fetchone()
    if cycle is None:
        abort(404)
    erreurs = []
    if request.method == "POST":
        erreurs, debut, fin, duree = valider_cycle(request.form, uid, id_exclu=id_cycle)
        if not erreurs:
            get_db().execute(
                "UPDATE Cycle SET dateDebut = ?, dateFin = ?, duree = ? WHERE idCycle = ? AND idUtilisateur = ?",
                (debut.isoformat(), fin.isoformat() if fin else None, duree, id_cycle, uid))
            get_db().commit()
            flash("Le cycle a bien été modifié.", "success")
            return redirect(url_for("cycles"))
    valeurs = request.form if request.method == "POST" else {
        "dateDebut": cycle["dateDebut"], "dateFin": cycle["dateFin"] or ""}
    return render_template("modifier_cycle.html", cycle=cycle, erreurs=erreurs, valeurs=valeurs)


@app.route("/cycles/<int:id_cycle>/supprimer", methods=["POST"])
@connexion_requise
def supprimer_cycle(id_cycle):
    cur = get_db().execute("DELETE FROM Cycle WHERE idCycle = ? AND idUtilisateur = ?",
                           (id_cycle, g.user["idUtilisateur"]))
    get_db().commit()
    if cur.rowcount:
        flash("Le cycle a été supprimé. Les symptômes associés ont été conservés.", "info")
    else:
        abort(404)
    return redirect(url_for("cycles"))


# --------------------------------------------------------------------------
# Suivi des symptômes (CRUD)
# --------------------------------------------------------------------------
def cycles_pour_liste(uid):
    return get_db().execute(
        "SELECT idCycle, dateDebut FROM Cycle WHERE idUtilisateur = ? ORDER BY dateDebut DESC", (uid,)).fetchall()


@app.route("/symptomes", methods=["GET", "POST"])
@connexion_requise
def symptomes():
    uid, db = g.user["idUtilisateur"], get_db()
    erreurs = []
    if request.method == "POST":
        erreurs, nom, intensite, jour, description, id_cycle = valider_symptome(request.form, uid)
        if not erreurs:
            db.execute(
                "INSERT INTO Symptome (idUtilisateur, idCycle, nom, intensite, dateSymptome, description) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (uid, id_cycle, nom, intensite, jour.isoformat(), description))
            db.commit()
            flash("Le symptôme a bien été enregistré.", "success")
            return redirect(url_for("symptomes"))
    filtre = request.args.get("intensite", "")
    requete = ("SELECT s.*, c.dateDebut AS debutCycle FROM Symptome s "
               "LEFT JOIN Cycle c ON c.idCycle = s.idCycle WHERE s.idUtilisateur = ?")
    params = [uid]
    if filtre in INTENSITES:
        requete += " AND s.intensite = ?"
        params.append(filtre)
    liste = db.execute(requete + " ORDER BY s.dateSymptome DESC, s.idSymptome DESC", params).fetchall()
    if request.method == "POST":
        valeurs = request.form
    else:
        valeurs = {"dateSymptome": request.args["dateSymptome"]} if en_date(request.args.get("dateSymptome")) else {}
    return render_template("symptomes.html", liste=liste, cycles=cycles_pour_liste(uid),
                           erreurs=erreurs, valeurs=valeurs, filtre=filtre,
                           courants=SYMPTOMES_COURANTS)


@app.route("/symptomes/<int:id_symptome>/modifier", methods=["GET", "POST"])
@connexion_requise
def modifier_symptome(id_symptome):
    uid, db = g.user["idUtilisateur"], get_db()
    s = db.execute("SELECT * FROM Symptome WHERE idSymptome = ? AND idUtilisateur = ?",
                   (id_symptome, uid)).fetchone()
    if s is None:
        abort(404)
    erreurs = []
    if request.method == "POST":
        erreurs, nom, intensite, jour, description, id_cycle = valider_symptome(request.form, uid)
        if not erreurs:
            db.execute(
                "UPDATE Symptome SET nom = ?, intensite = ?, dateSymptome = ?, description = ?, idCycle = ? "
                "WHERE idSymptome = ? AND idUtilisateur = ?",
                (nom, intensite, jour.isoformat(), description, id_cycle, id_symptome, uid))
            db.commit()
            flash("Le symptôme a bien été modifié.", "success")
            return redirect(url_for("symptomes"))
    valeurs = request.form if request.method == "POST" else {
        "nom": s["nom"], "intensite": s["intensite"], "dateSymptome": s["dateSymptome"],
        "description": s["description"], "idCycle": str(s["idCycle"] or "")}
    return render_template("modifier_symptome.html", s=s, cycles=cycles_pour_liste(uid),
                           erreurs=erreurs, valeurs=valeurs, courants=SYMPTOMES_COURANTS)


@app.route("/symptomes/<int:id_symptome>/supprimer", methods=["POST"])
@connexion_requise
def supprimer_symptome(id_symptome):
    cur = get_db().execute("DELETE FROM Symptome WHERE idSymptome = ? AND idUtilisateur = ?",
                           (id_symptome, g.user["idUtilisateur"]))
    get_db().commit()
    if not cur.rowcount:
        abort(404)
    flash("Le symptôme a été supprimé.", "info")
    return redirect(url_for("symptomes"))


# --------------------------------------------------------------------------
# Calendrier et statistiques
# --------------------------------------------------------------------------
@app.route("/calendrier")
@connexion_requise
def calendrier():
    return render_template("calendrier.html")


@app.route("/api/calendrier")
@connexion_requise
def api_calendrier():
    uid = g.user["idUtilisateur"]
    analyse = analyser_cycles(uid)
    periodes = [{"debut": c["dateDebut"], "fin": c["dateFin"] or c["dateDebut"],
                 "enCours": c["dateFin"] is None} for c in analyse["lignes"]]
    p = analyse["prediction"]
    prediction = ({"debut": p["debut"].isoformat(), "fin": p["fin"].isoformat()} if p else None)
    syms = get_db().execute(
        "SELECT idSymptome, nom, intensite, dateSymptome FROM Symptome WHERE idUtilisateur = ? "
        "ORDER BY dateSymptome", (uid,)).fetchall()
    return jsonify({
        "periodes": periodes, "prediction": prediction,
        "symptomes": [{"id": s["idSymptome"], "nom": s["nom"], "intensite": s["intensite"],
                       "date": s["dateSymptome"]} for s in syms]})


@app.route("/statistiques")
@connexion_requise
def statistiques():
    uid = g.user["idUtilisateur"]
    analyse = analyser_cycles(uid)
    nb_symptomes = get_db().execute("SELECT COUNT(*) FROM Symptome WHERE idUtilisateur = ?", (uid,)).fetchone()[0]
    return render_template("statistiques.html", analyse=analyse, nb_cycles=len(analyse["lignes"]),
                           nb_symptomes=nb_symptomes)


@app.route("/api/statistiques")
@connexion_requise
def api_statistiques():
    uid = g.user["idUtilisateur"]
    analyse = analyser_cycles(uid)
    court = lambda d: f"{d.day} {MOIS[d.month - 1][:4]}."
    longueurs = {"labels": [court(d) for d, _ in analyse["longueurs"]],
                 "valeurs": [l for _, l in analyse["longueurs"]]}
    avec_duree = [c for c in analyse["lignes"] if c["duree"]]
    durees = {"labels": [court(en_date(c["dateDebut"])) for c in avec_duree],
              "valeurs": [c["duree"] for c in avec_duree]}
    syms = get_db().execute("SELECT nom, intensite, dateSymptome FROM Symptome WHERE idUtilisateur = ?",
                            (uid,)).fetchall()
    # Regroupement insensible à la casse, on garde la première écriture rencontrée
    noms, libelles = Counter(), {}
    for s in syms:
        cle = s["nom"].lower()
        noms[cle] += 1
        libelles.setdefault(cle, s["nom"])
    top = noms.most_common(8)
    intens = Counter(s["intensite"] for s in syms)
    # Symptômes par mois sur les 6 derniers mois
    auj = date.today()
    mois_cles = []
    a, m = auj.year, auj.month
    for _ in range(6):
        mois_cles.append((a, m))
        m -= 1
        if m == 0:
            a, m = a - 1, 12
    mois_cles.reverse()
    par_mois = Counter((en_date(s["dateSymptome"]).year, en_date(s["dateSymptome"]).month) for s in syms)
    return jsonify({
        "longueurs": longueurs, "durees": durees,
        "symptomes": {"labels": [libelles[c] for c, _ in top], "valeurs": [n for _, n in top]},
        "intensites": {"labels": INTENSITES, "valeurs": [intens.get(i, 0) for i in INTENSITES]},
        "parMois": {"labels": [f"{MOIS[m - 1][:4]}. {a}" for a, m in mois_cles],
                    "valeurs": [par_mois.get(k, 0) for k in mois_cles]}})


# --------------------------------------------------------------------------
# Export des données (CSV, lisible dans Excel)
# --------------------------------------------------------------------------
@app.route("/export/<quoi>.csv")
@connexion_requise
def exporter(quoi):
    import csv
    import io
    from flask import Response
    uid, db = g.user["idUtilisateur"], get_db()
    sortie = io.StringIO()
    ecrivain = csv.writer(sortie, delimiter=";")
    if quoi == "cycles":
        ecrivain.writerow(["Début des règles", "Fin des règles", "Durée des règles (jours)"])
        for c in cycles_de(uid, "DESC"):
            ecrivain.writerow([c["dateDebut"], c["dateFin"] or "", c["duree"] or ""])
    elif quoi == "symptomes":
        ecrivain.writerow(["Date", "Symptôme", "Intensité", "Description"])
        for r in db.execute("SELECT * FROM Symptome WHERE idUtilisateur = ? ORDER BY dateSymptome DESC", (uid,)):
            ecrivain.writerow([r["dateSymptome"], r["nom"], r["intensite"], r["description"]])
    else:
        abort(404)
    return Response("\ufeff" + sortie.getvalue(), mimetype="text/csv",
                    headers={"Content-Disposition": f"attachment; filename=hercycle-{quoi}.csv"})


# --------------------------------------------------------------------------
# Profil
# --------------------------------------------------------------------------
@app.route("/profil", methods=["GET", "POST"])
@connexion_requise
def profil():
    uid, db = g.user["idUtilisateur"], get_db()
    erreurs = []
    valeurs = {"nom": g.user["nom"], "email": g.user["email"]}
    if request.method == "POST":
        nom = " ".join(request.form.get("nom", "").split())
        email = request.form.get("email", "").strip().lower()
        valeurs = {"nom": nom, "email": email}
        if not 2 <= len(nom) <= 60:
            erreurs.append("Le nom doit contenir entre 2 et 60 caractères.")
        if not EMAIL_RE.match(email):
            erreurs.append("L'adresse e-mail n'est pas valide.")
        elif db.execute("SELECT 1 FROM Utilisateur WHERE email = ? AND idUtilisateur != ?",
                        (email, uid)).fetchone():
            erreurs.append("Cette adresse e-mail est déjà utilisée par un autre compte.")
        if not erreurs:
            db.execute("UPDATE Utilisateur SET nom = ?, email = ? WHERE idUtilisateur = ?", (nom, email, uid))
            db.commit()
            flash("Vos informations ont bien été mises à jour.", "success")
            return redirect(url_for("profil"))
    stats = {
        "cycles": db.execute("SELECT COUNT(*) FROM Cycle WHERE idUtilisateur = ?", (uid,)).fetchone()[0],
        "symptomes": db.execute("SELECT COUNT(*) FROM Symptome WHERE idUtilisateur = ?", (uid,)).fetchone()[0]}
    return render_template("profil.html", erreurs=erreurs, valeurs=valeurs, stats=stats)


@app.route("/profil/mot-de-passe", methods=["POST"])
@connexion_requise
def changer_mot_de_passe():
    actuel = request.form.get("actuel", "")
    nouveau, confirmation = request.form.get("nouveau", ""), request.form.get("confirmation", "")
    if not check_password_hash(g.user["motDePasse"], actuel):
        flash("Le mot de passe actuel est incorrect.", "danger")
    elif valider_mot_de_passe(nouveau):
        flash(valider_mot_de_passe(nouveau), "danger")
    elif nouveau != confirmation:
        flash("Les deux nouveaux mots de passe ne correspondent pas.", "danger")
    else:
        get_db().execute("UPDATE Utilisateur SET motDePasse = ? WHERE idUtilisateur = ?",
                         (generate_password_hash(nouveau), g.user["idUtilisateur"]))
        get_db().commit()
        flash("Votre mot de passe a bien été modifié.", "success")
    return redirect(url_for("profil"))


@app.route("/profil/supprimer", methods=["POST"])
@connexion_requise
def supprimer_compte():
    if not check_password_hash(g.user["motDePasse"], request.form.get("motDePasse", "")):
        flash("Mot de passe incorrect : le compte n'a pas été supprimé.", "danger")
        return redirect(url_for("profil"))
    get_db().execute("DELETE FROM Utilisateur WHERE idUtilisateur = ?", (g.user["idUtilisateur"],))
    get_db().commit()
    session.clear()
    flash("Votre compte et toutes vos données ont été supprimés.", "info")
    return redirect(url_for("accueil"))


if __name__ == "__main__":
    app.run(debug=True)
