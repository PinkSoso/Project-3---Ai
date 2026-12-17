import pandas as pd

def formater_cout(valeur):
    """Coût exact à 2 décimales, comme dans la source."""
    if pd.isna(valeur):
        return "non communiqué"
    return f"{valeur:.2f} M€".replace(".", ",")

def formater_duree(valeur):
    """Durée en années et mois (5.0833 ans devient 5 ans et 1 mois)."""
    if pd.isna(valeur):
        return "non communiquée"
    ans, mois = divmod(round(valeur * 12), 12)
    if mois == 0:
        return f"{ans} ans"
    return f"{ans} ans et {mois} mois"

def projet_en_texte(ligne):
    domaine = ligne["Zone fonctionnelle"]
    if domaine == "ND":
        domaine = "non renseigné"
        
    texte = (
        f"Projet numérique de l'État : {ligne['Nom du projet']}. "
        f"Ministère porteur : {ligne['Ministère nom complet']} ({ligne['Ministère porteur']}). "
        f"Domaine : {domaine}. "
        f"Coût estimé : {formater_cout(ligne['Coût estimé'])}. "
        f"Durée prévisionnelle : {formater_duree(ligne['Durée corrigée (ans)'])}. "
        f"Projet interministériel : {ligne['Projet interministériel']}."
    )
    if ligne["Anomalie"]:
        texte += f" Attention : {ligne['Anomalie']}."
    return texte

def extraire_csv(chemin):
    """Lit le CSV des projets numériques et renvoie une fiche par projet."""
    nom_fichier = chemin.split("/")[-1]
    df = pd.read_csv(chemin, sep=";")
    df = df.dropna(axis="columns", how="all")
    projets = df.loc[:46].copy()

    for colonne in ["Durée prévisionnelle en année", "Coût estimé"]:
        projets[colonne] = pd.to_numeric(projets[colonne], errors="coerce")

    duree = "Durée prévisionnelle en année"
    anormal = projets[duree] > 15
    projets["Durée corrigée (ans)"] = projets[duree]
    projets.loc[anormal, "Durée corrigée (ans)"] = projets.loc[anormal, duree] / 12
    projets["Anomalie"] = ""
    projets.loc[anormal, "Anomalie"] = "Durée probablement saisie en mois, divisée par 12"

    morceaux = []
    for numero, ligne in projets.iterrows():
        morceaux.append({"texte": projet_en_texte(ligne), "source": nom_fichier,
                         "ligne": numero + 1, "type": "ligne_tableau"})
    return morceaux


if __name__ == "__main__":
    resultat = extraire_csv("data/raw/projets_numeriques.csv")
    print("Fiches :", len(resultat))
    print(resultat[39]["texte"])