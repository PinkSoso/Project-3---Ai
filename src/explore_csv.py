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