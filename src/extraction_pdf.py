import logging
import re
import pdfplumber

# Cache les avertissements de pdfminer, garde seulement les vraies erreurs
logging.getLogger("pdfminer").setLevel(logging.ERROR)

LIGATURES = {
    "": "fi",
    "": "ffi",
}


def est_vrai_tableau(tableau, seuil=0.5):
    """Renvoie True si le tableau contient assez de cellules remplies."""
    cellules = [cellule for ligne in tableau for cellule in ligne]
    if len(tableau) < 2 or len(tableau[0]) < 2 or len(cellules) == 0:
        return False
    remplies = [c for c in cellules if c is not None and c.strip() != ""]
    return len(remplies) / len(cellules) >= seuil

def part_texte_au_milieu(page):
    """Proportion des caractères situés dans la bande verticale du milieu."""
    milieu = page.width / 2
    bande = page.crop((milieu - 5, 0, milieu + 5, page.height))
    if len(page.chars) == 0:
        return 0
    return len(bande.chars) / len(page.chars)

def est_deux_colonnes(page, seuil=0.02):
    """Une page est en 2 colonnes si la bande du milieu est presque vide."""
    return part_texte_au_milieu(page) < seuil

def extraire_texte_colonnes(page):
    """Lit les 2 colonnes séparément, ou la page entière si elle n'en a qu'une."""
    if not est_deux_colonnes(page):
        return page.extract_text(x_tolerance=2) or ""
    milieu = page.width / 2
    gauche = page.crop((0, 0, milieu, page.height))
    droite = page.crop((milieu, 0, page.width, page.height))
    texte_gauche = gauche.extract_text(x_tolerance=2) or ""
    texte_droite = droite.extract_text(x_tolerance=2) or ""
    return texte_gauche + "\n" + texte_droite


def extraire_texte_propre(page):
    """Retire les zones de tableaux/graphiques, puis lit colonne par colonne."""
    for zone in page.find_tables():
        page = page.outside_bbox(zone.bbox)
    return extraire_texte_colonnes(page)


def nettoyer_texte(texte):
    """Remplace les caractères spéciaux du PDF et remet le texte en phrases."""
    for code, remplacement in LIGATURES.items():
        texte = texte.replace(code, remplacement)
    # "dévelop-\npement" devient "développement"
    texte = re.sub(r"([a-zà-ÿ])-\n([a-zà-ÿ])", r"\1\2", texte)
    # les autres sauts de ligne deviennent des espaces
    texte = texte.replace("\n", " ")
    # plusieurs espaces d'affilée deviennent un seul
    texte = re.sub(r" {2,}", " ", texte)
    return texte

def supprimer_vides(tableau):
    """Retire les lignes et les colonnes entièrement vides."""
    def remplie(cellule):
        return (cellule or "").strip() != ""

    lignes = [ligne for ligne in tableau if any(remplie(c) for c in ligne)]
    nb_colonnes = len(lignes[0])
    colonnes_utiles = [
        i for i in range(nb_colonnes)
        if any(remplie(ligne[i]) for ligne in lignes)
    ]
    return [[ligne[i] for i in colonnes_utiles] for ligne in lignes]

def tableau_en_markdown(tableau):
    """Convertit un tableau (liste de lignes) en texte Markdown."""
    tableau = supprimer_vides(tableau)
    lignes_propres = []
    for ligne in tableau:
        cellules = [nettoyer_texte(c or "").strip() for c in ligne]
        lignes_propres.append("| " + " | ".join(cellules) + " |")
    separateur = "| " + " | ".join(["---"] * len(tableau[0])) + " |"
    lignes_propres.insert(1, separateur)
    return "\n".join(lignes_propres)

def extraire_pdf(chemin):
    """Lit un PDF et renvoie la liste de ses morceaux (texte et tableaux)."""
    nom_fichier = chemin.split("/")[-1]
    morceaux = []
    with pdfplumber.open(chemin) as pdf:
        for numero, page in enumerate(pdf.pages, start=1):
            texte = nettoyer_texte(extraire_texte_propre(page)).strip()
            if texte:
                morceaux.append({"texte": texte, "source": nom_fichier,
                                 "page": numero, "type": "texte"})
            for tableau in page.extract_tables():
                if est_vrai_tableau(tableau):
                    morceaux.append({"texte": tableau_en_markdown(tableau),
                                     "source": nom_fichier,
                                     "page": numero, "type": "tableau"})
    return morceaux


if __name__ == "__main__":
    with pdfplumber.open("data/raw/rapport_ia.pdf") as pdf:
        page = pdf.pages[29]
        for tolerance in [3, 2, 1.5, 1]:
            print(f"--- x_tolerance = {tolerance}")
            print(page.extract_text(x_tolerance=tolerance)[:350])