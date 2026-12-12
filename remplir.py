"""Remplit la base avec le contenu du portfolio : À PERSONNALISER.

Les données ci-dessous sont celles d'une personne FICTIVE, Camille Martin.
Remplacez-les par les vôtres (votre CV, vos vrais projets), puis :

    flask --app app init-db       # recrée des tables vides
    python remplir.py             # les remplit

Ce script efface le contenu des tables avant de les remplir : vous pouvez
le relancer autant de fois que vous voulez. Il n'efface PAS le compte
administrateur.

Fichier fourni, mais c'est VOTRE contenu : modifiez-le librement.
"""
import sqlite3

from config import Config

PROFIL = {
    "nom": "Thomas Humbert",
    "titre": "Élève ingénieur en génie thermique et énergétique — alternant CVC",
    "bio": "Élève ingénieur à l'INSA Strasbourg en alternance dans un bureau "
           "d'études CVCS. Je dimensionne des installations de chauffage, de "
           "ventilation et de plomberie, et je développe mes propres outils de "
           "calcul pour gagner du temps et fiabiliser les études.",
    "email": "thomas.humbert@insa-strasbourg.fr",
    "ville": "Strasbourg",
    "github": "https://github.com/thomas-humbert-max",
    "linkedin": "https://www.linkedin.com/in/thomas-humbert-b4102a295",
}

# (categorie, titre, organisation, lieu, debut, fin, description)
EXPERIENCES = [
    ("pro", "Assistant chargé de projet CVCS (alternance)", "Illios Ingénierie",
     "Strasbourg", "2026-09", None,
     "Bureau d'études : coordination et appui sur plusieurs lots techniques, "
     "études thermiques, notes de calcul et schémas de principe."),
    ("pro", "Alternant en bureau d'exécution CVC", "Stallini",  # À VÉRIFIER : intitulé exact
     "Mulhouse", "2023-09", "2026-08",
     "Dimensionnement des réseaux de chauffage et de plomberie, sélection de "
     "pompes, schémas de principe pour des bâtiments collectifs."),
    ("formation", "Cycle ingénieur — Génie thermique, énergétique et environnement",
     "INSA Strasbourg", "Strasbourg", "2026-09", None,
     "Formation par apprentissage : thermique du bâtiment, hydronique, "
     "installations électriques, programmation Python."),
    ("formation", "BUT Métiers de la transition et de l'efficacité énergétiques",
     "IUT de Colmar", "Colmar", "2023-09", "2026-06",  # À VÉRIFIER : mois de fin
     "Parcours Optimisation énergétique pour le bâtiment et l'industrie, "
     "en alternance."),
]

# (nom, categorie, niveau de 1 à 5)   À VÉRIFIER : tous les niveaux
COMPETENCES = [
    ("Dimensionnement hydraulique", "Génie climatique", 4),
    ("Sélection de pompes", "Génie climatique", 4),
    ("Thermique du bâtiment", "Génie climatique", 3),
    ("Simulation thermique dynamique (Pléiades)", "Génie climatique", 3),
    ("Python", "Langages", 3), ("SQL", "Langages", 2),
    ("HTML / JavaScript", "Langages", 3), ("AutoLISP", "Langages", 2),
    ("AutoCAD", "Outils", 4), ("Excel", "Outils", 4),
    ("Git", "Outils", 2), ("Flask", "Outils", 2),
]

# (titre, slug, resume, description, technologies, lien_code, lien_demo, date)
PROJETS = [
    ("Mon portfolio", "mon-portfolio",
     "Ce site : un portfolio écrit en Python avec Flask et SQLite.",
     "Le site que vous lisez. Le serveur est écrit en Python avec Flask ; "
     "les données sont rangées dans une base SQLite.\n\n"
     "Il comporte un blog, un formulaire de contact, un espace "
     "d'administration protégé par mot de passe et une API JSON.",
     "Python, Flask, SQLite, HTML",
     "https://github.com/thomas-humbert-max/Portfolio-Python-Anatole-Thomas", None, "2026-12"),
    ("Outil de dimensionnement des chutes EU/EV", "chutes-eu-ev",
     "Calcul des diamètres de chutes et de collecteurs d'eaux usées selon le NF DTU 60.11.",
     "Application web qui applique la méthode du DTU 60.11 : débits de base des "
     "appareils, coefficients de simultanéité, choix des diamètres.\n\n"
     "Elle est accompagnée d'une fiche méthode pour les nouveaux arrivants.",
     "HTML, JavaScript", None, None, "2026-07"),
    ("Sélection de pompes", "selection-pompes",
     "Calcul de la HMT et tracé du point de fonctionnement d'une pompe.",
     "Outil de calcul des pertes de charge d'un réseau, de la hauteur "
     "manométrique totale et du point de fonctionnement sur la courbe pompe.\n\n"
     "Utilisé pour le chauffage, le bouclage ECS et la surpression.",
     "HTML, JavaScript", None, None, "2026-07"),
    ("Routines AutoLISP pour AutoCAD", "routines-autolisp",
     "Commandes AutoCAD sur mesure pour mesurer et coter plus vite les plans.",
     "Boîte à outils de routines AutoLISP pour les mesures et les cotations "
     "répétitives sur les plans de réseaux.",
     "AutoLISP, AutoCAD", None, None, "2026-09"),
    ("Application de dimensionnement du chauffage", "dimensionnement-chauffage",
     "Étude de réseau, radiateurs EN 442 et plancher chauffant, en ligne.",
     "Application web hébergée sur Netlify, avec une base de données de "
     "radiateurs de plusieurs fabricants.",
     "HTML, JavaScript, JSON", None, None, "2026-11"),  # À VÉRIFIER : lien_demo Netlify
]

# (titre, slug, contenu, publie, cree_le)
ARTICLES = [
    ("Pourquoi un portfolio ?", "pourquoi-un-portfolio",
     "Un CV tient sur une page. Un portfolio montre ce que l'on sait faire.\n\n"
     "En bureau d'études, je crée souvent mes propres outils de calcul. Ce site "
     "les rassemble, et j'en ai écrit moi-même le serveur en Python.",
     1, "2026-12-12 15:00"),
    ("Ce que j'ai appris sur SQL", "appris-sur-sql",
     "SELECT, INSERT, UPDATE, DELETE : quatre mots suffisent pour commencer.\n\n"
     "Le plus important : ne jamais coller une valeur dans une requête, "
     "toujours utiliser des paramètres, pour éviter l'injection SQL.",
     1, "2026-12-12 15:10"),
    ("Brouillon : mes outils de calcul", "brouillon-outils",
     "Article pas encore terminé.", 0, "2026-12-12 15:20"),
]


def remplir(chemin_bdd):
    bdd = sqlite3.connect(chemin_bdd)
    for table in ("profil", "experiences", "competences", "projets"):
        bdd.execute(f"DELETE FROM {table}")
    bdd.execute(
        "INSERT INTO profil (id, nom, titre, bio, email, ville, github, linkedin) "
        "VALUES (1, :nom, :titre, :bio, :email, :ville, :github, :linkedin)", PROFIL)
    bdd.executemany(
        "INSERT INTO experiences (categorie, titre, organisation, lieu, debut, fin, description) "
        "VALUES (?, ?, ?, ?, ?, ?, ?)", EXPERIENCES)
    bdd.executemany("INSERT INTO competences (nom, categorie, niveau) VALUES (?, ?, ?)",
                    COMPETENCES)
    bdd.executemany(
        "INSERT INTO projets (titre, slug, resume, description, technologies, lien_code, "
        "lien_demo, date) VALUES (?, ?, ?, ?, ?, ?, ?, ?)", PROJETS)
    try:
        bdd.execute("DELETE FROM articles")
        bdd.executemany(
            "INSERT INTO articles (titre, slug, contenu, publie, cree_le) VALUES (?, ?, ?, ?, ?)",
            ARTICLES)
    except sqlite3.OperationalError:
        print("Table articles absente (étape 2, schema.sql) : articles non insérés.")
    bdd.commit()
    bdd.close()


if __name__ == "__main__":
    remplir(Config.BASE_DE_DONNEES)
    print(f"Base remplie : {Config.BASE_DE_DONNEES}")