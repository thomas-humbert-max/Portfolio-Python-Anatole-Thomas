"""Étape 6 — L'API JSON (adresse /api/...).

Les mêmes données que les pages, mais en JSON : un autre programme (une
application mobile, un script Python avec requests, le site d'un ami…)
peut les lire sans analyser du HTML. jsonify(objet) transforme un dict ou
une liste Python en réponse JSON.

Essayez dans le navigateur :  http://127.0.0.1:5000/api/profil
ou en Python :
    import requests
    print(requests.get("http://127.0.0.1:5000/api/projets").json())

La première route est écrite : elle sert de modèle.
"""
from flask import Blueprint, jsonify, request, url_for

import db
from outils import extraire_resume

# Groupe de routes « api » : toutes les adresses commencent par /api
api = Blueprint("api", __name__)


# Le profil en JSON ; erreur 404 en JSON s'il n'existe pas
@api.route("/profil")
def profil():
    le_profil = db.lire_profil()
    if le_profil is None:
        return jsonify({"erreur": "profil introuvable"}), 404
    return jsonify(le_profil)


# Liste des projets, avec le même filtre ?techno= que la page /projets
@api.route("/projets")
def projets():
    """La liste des projets (dict complets, technologies en liste), filtrée
    par ?techno=... comme la page /projets."""
    techno = request.args.get("techno")
    # Même fonction que pour la page HTML : aucun SQL nouveau
    liste = db.lister_projets(techno=techno)
    return jsonify(liste)                # liste Python → JSON


# Un projet ; erreur en JSON (pas en page HTML) s'il est inconnu
@api.route("/projets/<slug>")
def projet(slug):
    """Un projet ; inconnu → {"erreur": "projet introuvable"} avec le code 404."""
    element = db.projet_par_slug(slug)
    if element is None:
        # Un programme attend du JSON, même pour une erreur
        return jsonify({"erreur": "projet introuvable"}), 404
    return jsonify(element)


# Articles publiés, résumés, avec l'adresse complète de chacun
@api.route("/articles")
def articles():
    """Les articles PUBLIÉS, sans leur contenu complet. Chaque élément :
        {"titre": ..., "slug": ..., "cree_le": ...,
         "resume": extraire_resume(contenu),
         "url": l'adresse COMPLÈTE de la page de l'article}
    """
    billets = db.lister_articles()       # publiés seulement par défaut
    resultat = []
    for billet in billets:
        # On construit un dict allégé : le résumé au lieu du contenu complet
        resultat.append({
            "titre": billet["titre"],
            "slug": billet["slug"],
            "cree_le": billet["cree_le"],
            "resume": extraire_resume(billet["contenu"]),
            # _external=True donne l'adresse complète, avec https://
            "url": url_for("pages.article", slug=billet["slug"], _external=True),
        })
    return jsonify(resultat)


# Tout le CV en une seule réponse JSON
@api.route("/cv")
def cv():
    """Le CV complet : {"profil": ..., "experiences": [...],
    "formations": [...], "competences": {...}}."""
    # Réutilise les fonctions de db.py déjà utilisées par la page /cv
    return jsonify({
        "profil": db.lire_profil(),
        "experiences": db.lister_experiences("pro"),
        "formations": db.lister_experiences("formation"),
        "competences": db.competences_par_categorie(),
    })