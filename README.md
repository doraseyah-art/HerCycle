# 🌸 HerCycle — Suivi du cycle menstruel et santé féminine

HerCycle est une application web qui permet de **suivre son cycle menstruel**, d'**enregistrer ses symptômes**, de consulter un **calendrier** et des **statistiques**, et de découvrir un **guide éducatif** sur la santé féminine.

> ⚠️ HerCycle est un outil d'information et de suivi personnel. Les estimations sont indicatives : l'application **ne remplace pas un avis médical** et ne pose **aucun diagnostic**.

Mini-projet de Génie logiciel — Institut Supérieur d'Informatique (ISI), année universitaire 2026-2027.
Réalisé par **Safe Kmema**, encadré par **Zakia Zouaghia**.

## Fonctionnalités

| Page | Description |
|------|-------------|
| Accueil | Présentation de HerCycle, atouts, foire aux questions, accès à l'inscription et à la connexion |
| Inscription / Connexion | Mots de passe hachés, sessions sécurisées, validation des formulaires |
| Tableau de bord | Anneau de progression du cycle, phase estimée, prochaines règles, durées moyennes, derniers symptômes |
| Suivi menstruel | Ajout, modification, suppression, historique et export CSV des cycles |
| Calendrier | Règles enregistrées, période estimée et symptômes, mois par mois |
| Symptômes | Ajout, modification, suppression, filtre par intensité, historique, export CSV |
| Statistiques | 5 graphiques Chart.js construits à partir de vos données réelles |
| Guide éducatif | 7 articles (cycle, hormones, SOPK, endométriose…) et un quiz de 8 questions |
| Profil | Modification des informations, du mot de passe, suppression du compte |

Chaque utilisatrice n'accède qu'à **ses propres données**.

## Technologies

HTML5, CSS3, JavaScript, Bootstrap 5, Bootstrap Icons, Chart.js, Python 3, Flask, SQLite.

## Installation et lancement sous Windows

Prérequis : **Python 3.10 ou plus récent** (cochez « Add Python to PATH » à l'installation) et une connexion Internet (Bootstrap, Chart.js et les polices sont chargés depuis un CDN).

Ouvrez **PowerShell** ou l'**Invite de commandes** dans le dossier du projet, puis :

```bat
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python app.py
```

Ouvrez ensuite votre navigateur à l'adresse : **http://127.0.0.1:5000**

La base de données SQLite (`database/hercycle.db`) est créée automatiquement au premier lancement, avec les articles éducatifs.

> Sous PowerShell, si l'activation est bloquée, exécutez une fois : `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

### Données de démonstration (facultatif)

Pour présenter le projet avec des données déjà remplies :

```bat
python donnees_demo.py
```

Connectez-vous ensuite avec **demo@hercycle.fr** / **Demo1234**.

## Structure du projet

```
HerCycle/
├── app.py                 # Application Flask : routes, validation, logique métier
├── config.py              # Configuration (clé secrète, base de données)
├── seed_articles.py       # Articles éducatifs insérés au premier lancement
├── donnees_demo.py        # Compte et données de démonstration
├── requirements.txt
├── database/
│   └── schema.sql         # Tables Utilisateur, Cycle, Symptome, Article
├── templates/             # Pages HTML (Jinja2), toutes en français
└── static/
    ├── css/style.css      # Charte graphique (palette rose / mauve)
    ├── js/                # calendrier.js, statistiques.js, quiz.js, main.js
    └── images/            # Logos HerCycle et ISI
```

## Conformité avec la conception UML

- **Diagramme de classes** : tables `Utilisateur` (1) → `Cycle` (0..*), `Utilisateur` (1) → `Symptome` (0..*), `Cycle` (0..1) → `Symptome` (0..*), et `Article`.
- **Cas d'utilisation** : visiteur (guide, inscription, connexion) et utilisatrice (profil, cycles, calendrier, symptômes, statistiques). Le suivi du cycle inclut l'historique, la durée moyenne et l'estimation des prochaines règles.
- **Diagramme de séquence** : Interface web → serveur Flask → base SQLite pour la connexion, la saisie du cycle et l'ajout des symptômes.

## Comment l'estimation des règles est-elle calculée ?

1. Durée du cycle = nombre de jours entre deux débuts de règles consécutifs.
2. Moyenne des durées plausibles (15 à 90 jours) ; **28 jours par défaut** s'il n'y a qu'un seul cycle.
3. Prochaines règles = début des dernières règles + durée moyenne du cycle.

## Sécurité

- Mots de passe hachés (Werkzeug), jamais stockés en clair.
- Jeton **CSRF** sur tous les formulaires, cookies de session `HttpOnly` et `SameSite`.
- Requêtes SQL paramétrées (protection contre l'injection SQL).
- Contrôle d'accès : chaque requête est filtrée par l'identifiant de l'utilisatrice connectée.
- Avant une mise en ligne, définissez la variable d'environnement `SECRET_KEY` avec une valeur secrète et désactivez le mode `debug`.

## Publier sur GitHub

```bat
git init
git add .
git commit -m "HerCycle : version initiale"
git branch -M main
git remote add origin https://github.com/VOTRE-NOM/hercycle.git
git push -u origin main
```

Le fichier `.gitignore` exclut déjà l'environnement virtuel et la base de données locale.
