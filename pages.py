"""Étapes 3 et 4 — Les pages publiques du portfolio.

Une route = une URL + une fonction qui RENVOIE la réponse. Ici, presque
toujours : render_template("gabarit.html", variable=valeur, ...).
Le gabarit (dossier templates/) est fourni : il attend des variables
précises, listées en tête de chaque fichier HTML et dans le sujet.

La route accueil() est écrite : elle sert de modèle.
"""
from flask import (Blueprint, abort, current_app, flash, redirect,
                   render_template, request, url_for)

import db
from outils import paginer, temps_de_lecture, valider_contact

# Groupe de routes « pages » : url_for("pages.cv") désigne la route cv
pages = Blueprint("pages", __name__)


# Page d'accueil : les 3 derniers projets et les 3 derniers articles
@pages.route("/")
def accueil():
    return render_template(
        "accueil.html",
        projets=db.lister_projets(limite=3),
        articles=db.lister_articles(limite=3),
    )


# Page CV : expériences pro, formations et compétences, lues dans la base
@pages.route("/cv")
def cv():
    """Gabarit cv.html ; variables : experiences (catégorie "pro"),
    formations (catégorie "formation"), competences (le dict de
    competences_par_categorie)."""
    return render_template(
        "cv.html",
        experiences=db.lister_experiences("pro"),
        formations=db.lister_experiences("formation"),
        competences=db.competences_par_categorie(),
    )


# Liste des projets, avec un filtre facultatif par technologie
@pages.route("/projets")
def projets():
    """Gabarit projets.html ; variables : projets, technologies (toutes,
    pour les boutons de filtre), techno (le filtre choisi, ou None).
    Le filtre arrive dans l'URL :  /projets?techno=Flask"""
    # Lit ?techno=... dans l'adresse ; None si absent
    techno = request.args.get("techno")
    return render_template(
        "projets.html",
        projets=db.lister_projets(techno=techno),
        technologies=db.toutes_technologies(),   # pour les boutons de filtre
        techno=techno,                           # pour surligner le filtre actif
    )


# Page d'un projet ; <slug> est le morceau d'adresse reçu en paramètre
@pages.route("/projets/<slug>")
def projet(slug):
    """Gabarit projet.html ; variable : projet. Projet inconnu → 404."""
    element = db.projet_par_slug(slug)
    if element is None:
        abort(404)                       # projet inexistant : page introuvable
    return render_template("projet.html", projet=element)


# Blog paginé : compter, puis paginer, puis lire les articles (l'ordre compte)
@pages.route("/blog")
def blog():
    """Gabarit blog.html ; variables : articles (ceux de la page), pagination
    (le dict de paginer). Seuls les articles PUBLIÉS apparaissent ; le nombre
    par page est current_app.config["ARTICLES_PAR_PAGE"]. La page arrive dans
    l'URL :  /blog?page=2  (page 1 si absente ou pas un nombre)."""
    # type=int convertit en entier ; 1 si absent ou invalide
    page = request.args.get("page", 1, type=int)
    total = db.compter_articles()
    par_page = current_app.config["ARTICLES_PAR_PAGE"]
    # paginer corrige une page trop grande (?page=50) et calcule le décalage
    pagination = paginer(total, page, par_page)
    articles = db.lister_articles(
        limite=par_page,                 # LIMIT en SQL
        decalage=pagination["decalage"], # OFFSET en SQL, avec la page corrigée
    )
    return render_template(
        "blog.html",
        articles=articles,
        pagination=pagination,
    )


# Page d'un article : 404 s'il n'existe pas ou si c'est un brouillon
@pages.route("/blog/<slug>")
def article(slug):
    """Gabarit article.html ; variables : article, minutes (temps de lecture).
    Article inconnu OU brouillon → 404."""
    # article_par_slug ne renvoie que les articles publiés
    billet = db.article_par_slug(slug)
    if billet is None:
        abort(404)
    return render_template(
        "article.html",
        article=billet,
        minutes=temps_de_lecture(billet["contenu"]),
    )


# Formulaire de contact : GET affiche, POST traite (motif POST-redirect-GET)
@pages.route("/contact", methods=["GET", "POST"])
def contact():
    """Gabarit contact.html ; variables : erreurs (dict) et valeurs (ce que
    le visiteur a déjà tapé, pour ne pas lui faire tout retaper).

    GET  : formulaire vide (erreurs = {}, valeurs = {}).
    POST : valider_contact(request.form)
- erreurs → on réaffiche le formulaire, avec le code HTTP 400 ;
- sinon   → ajouter_message(...) avec les valeurs SANS les espaces
             autour, flash("Merci, votre message a bien été envoyé.", "succes"),
             puis redirect vers la page de contact (GET).
    Anti-robot : le formulaire contient un champ caché « site_web » qu'un
    humain ne voit pas. S'il est rempli, faites comme si tout allait bien
    (même flash, même redirection) mais N'ENREGISTREZ RIEN.
    """
    if request.method == "POST":
        # Champ caché rempli = robot : même réponse, mais rien n'est enregistré
        if request.form.get("site_web", "").strip():
            flash("Merci, votre message a bien été envoyé.", "succes")
            return redirect(url_for("pages.contact"))

        # Le texte peut arriver sous le nom "contenu" ou "message"
        texte_message = (
            request.form.get("contenu") or request.form.get("message") or ""
        ).strip()
        # Valeurs nettoyées, gardées pour réafficher le formulaire en cas d'erreur
        valeurs = {
            "nom": request.form.get("nom", "").strip(),
            "email": request.form.get("email", "").strip(),
            "sujet": request.form.get("sujet", "").strip(),
            "contenu": texte_message,
            "message": texte_message,
        }
        erreurs = valider_contact(request.form)
        if erreurs:
            # Erreur : on réaffiche avec le code 400 et les champs déjà tapés
            return (
                render_template("contact.html", erreurs=erreurs, valeurs=valeurs),
                400,
            )

        # Tout est bon : on enregistre dans la base
        db.ajouter_message(
            valeurs["nom"],
            valeurs["email"],
            valeurs["sujet"],
            valeurs["contenu"],
        )
        flash("Merci, votre message a bien été envoyé.", "succes")
        # Redirection : un F5 ne renverra pas le formulaire une deuxième fois
        return redirect(url_for("pages.contact"))

    # GET : formulaire vide
    return render_template("contact.html", erreurs={}, valeurs={})