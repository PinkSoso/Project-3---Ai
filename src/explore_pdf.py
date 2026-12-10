import logging
import pdfplumber

# Cache les avertissements de pdfminer, garde seulement les vraies erreurs
logging.getLogger("pdfminer").setLevel(logging.ERROR)


def est_vrai_tableau(tableau, seuil=0.5):
    """Renvoie True si le tableau contient assez de cellules remplies."""
    cellules = [cellule for ligne in tableau for cellule in ligne]
    if len(tableau) < 2 or len(cellules) == 0:
        return False
    remplies = [c for c in cellules if c is not None and c.strip() != ""]
    return len(remplies) / len(cellules) >= seuil

def extraire_texte_colonnes(page):
    """Lit la colonne de gauche puis celle de droite."""
    milieu = page.width / 2
    gauche = page.crop((0, 0, milieu, page.height))
    droite = page.crop((milieu, 0, page.width, page.height))
    texte_gauche = gauche.extract_text() or ""
    texte_droite = droite.extract_text() or ""
    return texte_gauche + "\n" + texte_droite

def extraire_texte_propre(page):
    """Retire les zones de tableaux/graphiques, puis lit colonne par colonne."""
    for zone in page.find_tables():
        page = page.outside_bbox(zone.bbox)
    return extraire_texte_colonnes(page)

chemin = "data/raw/rapport_cdc.pdf"

with pdfplumber.open(chemin) as pdf:
    page = pdf.pages[16]  # page 17 (index 16, car Python compte depuis 0)
    tableaux = page.extract_tables()

    for i, tableau in enumerate(tableaux, start=1):
        if est_vrai_tableau(tableau):
            print(f"===== Tableau {i} : {len(tableau)} lignes =====")
            for ligne in tableau:
                print(ligne)
        else:
            print(f"Tableau {i} ignoré (presque vide) :") 

    print("----- TEXTE PAGE 17 -----")
    print(extraire_texte_propre(page))