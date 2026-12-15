import pandas as pd

chemin = "data/raw/projets_numeriques.csv"

# 1. Lire le fichier : séparateur point-virgule, à la française
df = pd.read_csv(chemin, sep=";")
print("Taille brute :", df.shape)

# 2. Supprimer les colonnes entièrement vides
df = df.dropna(axis="columns", how="all")
print("Taille sans colonnes vides :", df.shape)
print("Colonnes :", df.columns.tolist())

# 3. Repérer les lignes entièrement vides (séparations entre tableaux)
lignes_vides = df.isna().all(axis="columns")
print("Lignes vides aux positions :", df.index[lignes_vides].tolist())

# 4. Garder uniquement le premier tableau (lignes 0 à 46)
projets = df.loc[:46].copy()
print("Nombre de projets :", len(projets))

# 5. Convertir les colonnes de chiffres en nombres
for colonne in ["Durée prévisionnelle en année", "Coût estimé"]:
    projets[colonne] = pd.to_numeric(projets[colonne], errors="coerce")

# 6. Statistiques descriptives
print(projets[["Durée prévisionnelle en année", "Coût estimé"]].describe())

# 7. Projets à la durée anormale (plus de 15 ans)
suspects = projets[projets["Durée prévisionnelle en année"] > 15]
print(suspects[["Nom du projet", "Durée prévisionnelle en année", "Coût estimé"]])

# 8. Projets sans chiffres
sans_cout = projets[projets["Coût estimé"].isna()]
print(sans_cout[["Nom du projet", "Durée prévisionnelle en année"]])

# 9. Correction traçable des durées saisies en mois
colonne = "Durée prévisionnelle en année"
anormal = projets[colonne] > 15
projets["Durée corrigée (ans)"] = projets[colonne]
projets.loc[anormal, "Durée corrigée (ans)"] = projets.loc[anormal, colonne] / 12
projets["Anomalie"] = ""
projets.loc[anormal, "Anomalie"] = "Durée probablement saisie en mois, divisée par 12"

print(projets.loc[anormal, ["Nom du projet", colonne, "Durée corrigée (ans)", "Anomalie"]])
print("Médiane corrigée :", projets["Durée corrigée (ans)"].median())
print("Moyenne corrigée :", projets["Durée corrigée (ans)"].mean())

# 10. Contrôle de cohérence : la description cite-t-elle son propre projet ?
desc = "Description et objectifs du projet allegée"

def cite_son_projet(ligne):
    premier_mot = str(ligne["Nom du projet"]).split(" ")[0].lower()
    return premier_mot in str(ligne[desc]).lower()

projets["Description cohérente"] = projets.apply(cite_son_projet, axis="columns")
print(projets["Description cohérente"].value_counts())

# 11. Transformer chaque projet en texte pour le RAG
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


morceaux = []
for numero, ligne in projets.iterrows():
    morceaux.append({
        "texte": projet_en_texte(ligne),
        "source": "projets_numeriques.csv",
        "ligne": numero + 1,
        "type": "ligne_tableau",
    })

print("Nombre de fiches :", len(morceaux))
print(morceaux[29])