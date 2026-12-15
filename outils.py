"""Étape 1 — Fonctions utilitaires « pures ».

Aucune de ces fonctions ne touche au web ni à la base de données : elles
reçoivent des valeurs et RENVOIENT un résultat (elles n'affichent rien).
On les teste donc sans lancer le site :

    python -m pytest tests/test_etape1_outils.py

Les deux premières fonctions sont écrites : elles servent de modèle.
"""
import math
import unicodedata

from a_faire import AFaire

MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin",
        "juil.", "août", "sept.", "oct.", "nov.", "déc."]


# --------------------------------------------------------------------------
# Écrites pour vous (modèles)
# --------------------------------------------------------------------------
def temps_de_lecture(texte, mots_par_minute=200):
    """Nombre de minutes pour lire `texte`, arrondi au-dessus, au moins 1.

    >>> temps_de_lecture("un deux trois")
    1
    >>> temps_de_lecture("mot " * 401)
    3
    """
    nb_mots = len(texte.split())
    return max(1, math.ceil(nb_mots / mots_par_minute))


def liste_technologies(chaine):
    """Découpe « Python, Flask ,  SQLite, » en ["Python", "Flask", "SQLite"].

    Les espaces autour des noms et les morceaux vides sont retirés.
    """
    return [morceau.strip() for morceau in chaine.split(",") if morceau.strip()]


# --------------------------------------------------------------------------
# À écrire
# --------------------------------------------------------------------------
def slugifier(titre):
    """Transforme un titre en « slug », le morceau d'URL qui l'identifie.

    >>> slugifier("Mon Premier Article !")
    'mon-premier-article'
    >>> slugifier("  Été 2026 : bilan & perspectives ")
    'ete-2026-bilan-perspectives'
    >>> slugifier("???")
    'sans-titre'

    Règles : minuscules ; accents retirés ; toute suite de caractères qui
    ne sont ni des lettres ni des chiffres devient UN seul tiret ; pas de
    tiret au début ni à la fin ; « sans-titre » si rien ne reste.
    """
    # NFKD sépare « é » en « e » + accent ; encode ascii supprime l'accent
    sans_accents = unicodedata.normalize("NFKD", titre).encode("ascii", "ignore").decode()
    sans_accents = sans_accents.lower()
    slug = ""
    for c in sans_accents:
        if c.isalnum():                  # lettre ou chiffre : on garde
            slug = slug + c
        elif not slug.endswith("-"):     # sinon un tiret, jamais deux de suite
            slug = slug + "-"
    slug = slug.strip("-")               # pas de tiret au début ni à la fin
    if slug == "":                       # cas « ??? »
        return "sans-titre"
    return slug


def email_valide(email):
    """Vérification SIMPLE d'une adresse électronique.

    Valide si : aucun espace ; exactement un « @ » ; au moins un caractère
    avant le « @ » ; après le « @ », un point qui n'est ni le premier ni
    le dernier caractère.

    >>> email_valide("camille.martin@exemple.fr")
    True
    >>> email_valide("camille@exemple")
    False
    """
    if " " in email:
        return False
    if email.count("@") != 1:
        return False
    avant, apres = email.split("@")      # on coupe en deux autour du @
    if avant == "":
        return False
    if "." not in apres:
        return False
    if apres.startswith(".") or apres.endswith("."):
        return False
    return True


def valider_contact(formulaire):
    """Vérifie le formulaire de contact ; renvoie un dict {champ: message}.

    `formulaire` se comporte comme un dict (clés "nom", "email", "sujet",
    "message") ; une clé peut manquer. Les espaces au début et à la fin des
    valeurs ne comptent pas. Règles, et messages EXACTS attendus :

      nom     obligatoire, 2 à 100 caractères
              "Indiquez votre nom (2 à 100 caractères)."
      email   doit être valide (email_valide)
              "Adresse électronique invalide."
      sujet   facultatif, 150 caractères au plus
              "Le sujet ne doit pas dépasser 150 caractères."
      message obligatoire, 10 à 2000 caractères
              "Le message doit faire entre 10 et 2000 caractères."

    Un dict VIDE signifie : tout est correct.
    """
    erreurs = {}

    nom = formulaire.get("nom", "").strip()
    if len(nom) < 2 or len(nom) > 100:
        erreurs["nom"] = "Indiquez votre nom (2 à 100 caractères)."

    email = formulaire.get("email", "").strip()
    if not email_valide(email):
        erreurs["email"] = "Adresse électronique invalide."

    sujet = formulaire.get("sujet", "").strip()
    if len(sujet) > 150:
        erreurs["sujet"] = "Le sujet ne doit pas dépasser 150 caractères."

    message = formulaire.get("message", "").strip()
    if len(message) < 10 or len(message) > 2000:
        erreurs["message"] = "Le message doit faire entre 10 et 2000 caractères."

    return erreurs


def formater_periode(debut, fin):
    """Met en forme une période « AAAA-MM » → texte lisible.

    >>> formater_periode("2023-09", "2025-06")
    'sept. 2023 – juin 2025'
    >>> formater_periode("2025-09", None)
    "sept. 2025 – aujourd'hui"

    Le tiret est le caractère « – » (tiret demi-cadratin), entouré
    d'espaces. Utilisez la liste MOIS.
    """
    def formater_date(date):
        annee, mois = date.split("-")
        return MOIS[int(mois) - 1] + " " + annee    # -1 car la liste commence à 0

    if fin is None:                      # None = période encore en cours
        texte_fin = "aujourd'hui"
    else:
        texte_fin = formater_date(fin)
    return formater_date(debut) + " – " + texte_fin


def duree(debut, fin, aujourdhui):
    """Durée d'une période, en texte : "8 mois", "1 an", "2 ans 3 mois".

    `debut` et `fin` sont au format « AAAA-MM » ; `fin` vaut None pour une
    période en cours, on prend alors `aujourdhui` (même format). Le mois de
    début et le mois de fin comptent tous les deux :

    >>> duree("2025-01", "2025-01", "2026-11")
    '1 mois'
    >>> duree("2024-09", "2025-08", "2026-11")
    '1 an'
    >>> duree("2023-09", None, "2026-11")
    '3 ans 3 mois'
    """
    # aujourdhui est un paramètre (pas date.today()) pour que la fonction soit testable
    if fin is None:
        fin = aujourdhui

    annee_debut, mois_debut = debut.split("-")
    annee_fin, mois_fin = fin.split("-")
    total = (int(annee_fin) - int(annee_debut)) * 12 + (int(mois_fin) - int(mois_debut)) + 1

    annees = total // 12                 # division entière
    mois = total % 12                    # reste

    morceaux = []
    if annees == 1:
        morceaux.append("1 an")          # singulier
    elif annees > 1:
        morceaux.append(str(annees) + " ans")
    if mois > 0:
        morceaux.append(str(mois) + " mois")    # « mois » est invariable
    return " ".join(morceaux)


def decouper_paragraphes(texte):
    """Découpe un texte en paragraphes (séparés par au moins une ligne vide).

    Dans un paragraphe, les retours à la ligne deviennent des espaces.
    Les paragraphes vides disparaissent.

    >>> decouper_paragraphes("Bonjour\\ntout le monde.\\n\\n\\nSecond.\\n")
    ['Bonjour tout le monde.', 'Second.']
    """
    paragraphes = []
    courant = []                         # lignes du paragraphe en cours
    for ligne in texte.splitlines():
        if ligne.strip() == "":          # ligne vide → on ferme le paragraphe
            if courant:
                paragraphes.append(" ".join(courant))
                courant = []
        else:
            courant.append(ligne.strip())
    if courant:                          # dernier paragraphe, sans ligne vide après
        paragraphes.append(" ".join(courant))
    return paragraphes


def extraire_resume(texte, longueur=160):
    """Début du texte, pour les listes d'articles.

    Si le texte (espaces multiples et retours à la ligne réduits à un seul
    espace) tient en `longueur` caractères, il est renvoyé tel quel. Sinon
    on garde les mots ENTIERS qui tiennent dans `longueur` caractères et on
    ajoute « … » (un seul caractère).

    >>> extraire_resume("Un texte court.")
    'Un texte court.'
    >>> extraire_resume("un deux trois quatre", 12)
    'un deux…'
    """
    texte = " ".join(texte.split())      # réduit tous les espaces à un seul
    if len(texte) <= longueur:
        return texte

    resume = ""
    for mot in texte.split():
        if resume == "":
            candidat = mot
        else:
            candidat = resume + " " + mot
        if len(candidat) > longueur:     # le mot suivant ne tient plus : stop
            break
        resume = candidat
    return resume + "…"


def paginer(nb_elements, page, par_page):
    """Calcule la pagination d'une liste de `nb_elements` éléments.

    Renvoie un dict :
      "page"       la page affichée, ramenée entre 1 et nb_pages ;
      "nb_pages"   au moins 1 (une liste vide a une page, vide) ;
      "decalage"   le nombre d'éléments à sauter (OFFSET en SQL) ;
      "precedente" le numéro de la page précédente, ou None ;
      "suivante"   le numéro de la page suivante, ou None.

    >>> paginer(12, 2, 5)
    {'page': 2, 'nb_pages': 3, 'decalage': 5, 'precedente': 1, 'suivante': 3}
    """
    nb_pages = max(1, math.ceil(nb_elements / par_page))
    page = max(1, min(page, nb_pages))   # ?page=50 devient la dernière page
    decalage = (page - 1) * par_page

    if page > 1:
        precedente = page - 1
    else:
        precedente = None                # pas de page avant la 1
    if page < nb_pages:
        suivante = page + 1
    else:
        suivante = None                  # pas de page après la dernière

    return {
        "page": page,
        "nb_pages": nb_pages,
        "decalage": decalage,
        "precedente": precedente,
        "suivante": suivante,
    }