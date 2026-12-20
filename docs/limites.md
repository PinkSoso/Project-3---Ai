# Extraction PDF : problèmes rencontrés et limites

Documents testés : rapports publics de la Cour des comptes (politique de recherche et d'innovation, stratégie nationale pour l'IA).
Outil : `pdfplumber`.

| Problème observé | Solution appliquée | Limite restante |
| --- | --- | --- |
| Pages en 2 colonnes lues ligne par ligne, de gauche à droite : les phrases des deux colonnes sont mélangées. À l'inverse, couper une page à 1 colonne tranchait chaque ligne en deux (chiffres clés perdus p. 12) | Détection automatique : une page est en 2 colonnes si la bande verticale du milieu contient moins de 2 % des caractères (seuil mesuré : 0,3 à 1,1 % pour 2 colonnes, 3,4 à 3,5 % pour 1 colonne). Seules ces pages sont coupées en deux (`crop`) | Seuil calé sur 5 pages de 2 documents, à vérifier sur d'autres. L'ordre reste imparfait quand un graphique coupe une page à 2 colonnes |
| Infographies, schémas et graphiques détectés comme des tableaux (faux positifs) | Filtre `est_vrai_tableau` : au moins 2 lignes, 2 colonnes et 50 % de cellules remplies | Seuil choisi à la main, à ajuster selon les documents |
| Texte des graphiques (étiquettes inclinées) lu lettre par lettre : bruit dans le texte | Les zones de tableaux et de graphiques sont retirées avant la lecture du texte (`outside_bbox`) | Les vrais tableaux sont extraits à part pour éviter les doublons |
| Chiffres des graphiques non lus (ce sont des dessins, pas du texte) | Aucune | Information perdue. Piste : modèle multimodal capable de lire les images |
| Ligatures (« fi », « ffi ») encodées avec des caractères spéciaux non reconnus | Table de remplacement (`LIGATURES`) dans `nettoyer_texte` | Certaines ligatures ne sont pas décodées du tout (« Chires », « eort », « scale »). Et un même code peut valoir « ffi » ou « ff » selon le document : la règle corrige « inefficient » mais crée « Chiffires ». Une correction automatique peut introduire des erreurs |
| Mots coupés en fin de ligne (« dévelop- / pement ») | Expression régulière qui recolle les mots coupés entre deux minuscules | Les mots composés coupés sur un tiret peuvent être mal recollés |
| Mots collés (« certifieretfiabiliser », « depuis2022 ») dus au texte justifié | Réglage `x_tolerance=2` (au lieu de 3 par défaut), choisi en comparant 3, 2, 1,5 et 1 : dès 2 tous les mots sont séparés, sans couper de mot | Valeur testée sur une page, à surveiller |
| En-têtes et notes de bas de page coupés par la séparation des colonnes (« L'INNOVA » / « VATION ») | Aucune | Peu de texte concerné, impact faible sur la recherche |
| En-têtes de tableaux éclatés sur plusieurs lignes et décalés d'une colonne | Suppression des lignes et colonnes vides ; conversion en Markdown | En-têtes encore difficiles à lire. Pistes : outils spécialisés (Docling, Camelot) ou reformatage par un LLM |

## Effet mesuré des corrections

Après détection des colonnes et réglage des espaces : 821 chunks (846 avant), les 3 questions de test trouvent toujours le bon passage en 1re position, et le score du passage sur le crédit d'impôt recherche passe de 0,651 à 0,683, car il contient désormais les chiffres clés.

## Risque principal pour l'audit

Une erreur d'extraction peut devenir une erreur de chiffre dans la réponse, ou un chiffre associé au mauvais sujet.
C'est pourquoi chaque morceau extrait garde sa **source et son numéro de page** : toute réponse du RAG doit pouvoir être vérifiée dans le document d'origine.
L'évaluation (étape 5) mesurera si ces limites dégradent réellement la qualité des réponses.

# Données CSV : audit du fichier des grands projets numériques de l'État

Fichier : `projets_numeriques.csv` (données des graphiques G1 à G9, DINUM). Outil : `pandas`.

| Anomalie observée | Traitement appliqué | Limite restante |
| --- | --- | --- |
| 4 tableaux différents empilés dans un seul fichier, séparés par des lignes vides | Seul le 1er tableau (47 projets, le plus complet) est conservé | Les 3 autres tableaux ne sont pas exploités |
| 49 colonnes entièrement vides sur 61 | Suppression avec `dropna(axis="columns", how="all")` | Aucune |
| Texte dans des colonnes de chiffres (« En cadrage ») | Conversion avec `pd.to_numeric(errors="coerce")` : le texte devient une valeur manquante | 3 projets sans durée ni coût |
| Durées impossibles : 154 ans (SI SAMU) et 168 ans (SIRHEN), qui faisaient passer la moyenne de 7,2 à 13,9 ans | Hypothèse : saisie en mois. Colonne corrigée (÷ 12) ajoutée, valeur d'origine conservée, anomalie signalée dans une colonne dédiée | Hypothèse non confirmée par la source |
| Coûts à 0 dans le 3e tableau : il s'agit de chiffres volontairement non publiés par la DINUM (projets en appel d'offres ou en révision), pas de projets gratuits | Non concerné (seul le 1er tableau est utilisé, où ces valeurs sont vides). Règle : un 0 qui signifie « inconnu » doit devenir une valeur manquante | — |
| Contradiction entre tableaux : SI SAMU et SIRHEN ont 290 M€ et 496 M€ dans le 1er tableau, mais 0 dans le 3e ; INPT est rattaché à l'Intérieur dans le 1er et à la Justice dans le 3e ; sigles différents (MAr / MINARM) | Le 1er tableau est retenu comme référence | Incohérences à confirmer avec le rapport d'origine |
| Descriptions décalées : aucune des 47 descriptions ne cite son propre projet (contrôle automatique), beaucoup citent un autre projet | Descriptions exclues des données envoyées au RAG | Perte de l'information descriptive. Piste : réaligner chaque description sur le projet qu'elle cite |

## Principe retenu

On ne corrige jamais une donnée en silence : la valeur d'origine est conservée, la correction et sa justification sont visibles. Une information fausse (description décalée) est exclue plutôt que transmise au LLM, car le RAG la répéterait avec assurance.

## Génération (qwen2.5:3b via Ollama)

### Tests réalisés (3 questions)

| Question | Réponse | Source citée | Résultat |
|---|---|---|---|
| Combien coûte le projet SIRHEN ? | 496,48 M€ | projets_numeriques.csv, ligne 40 | Correct, chiffre exact |
| Combien coûte le crédit d'impôt recherche ? | 8 Md€ en 2025 | rapport_cdc.pdf, page 13 | Correct, année vérifiée dans le PDF |
| Quel est le budget de la NASA ? (question piège) | Refus | aucune | Correct, pas d'invention |

### Problème corrigé : sources affichées à tort

Au départ, les 5 extraits récupérés étaient tous affichés comme sources, même quand le modèle
ne les utilisait pas, y compris pour un refus. C'était trompeur pour un auditeur.
Correction : seules les sources dont le numéro [n] apparaît dans la réponse sont affichées,
avec leur numéro d'origine. Un refus n'affiche aucune source.

### Performance matérielle

- GPU NVIDIA MX250, 2 Go de VRAM : le modèle (2,5 Go en mémoire avec un contexte de 4096)
  ne tient pas entièrement sur la carte. `ollama ps` indique 74 % CPU / 26 % GPU.
- La durée dépend surtout de la quantité de texte à lire (le prompt), pas de la taille du contexte.

| Nombre d'extraits (k) | SIRHEN | CIR | NASA |
|---|---|---|---|
| k = 5 | 100 s | 104 s | 112 s |
| k = 3 | 55 s | 67 s | 68 s |

Choix retenu : k = 3. Les réponses sont identiques et le temps baisse de 35 à 47 %.

### Limites connues

- Seulement 3 questions testées : une évaluation plus complète est prévue (étape 5).
- Le refus est détecté par la phrase exacte : si le modèle la reformule, il ne serait pas
  reconnu et des sources pourraient s'afficher.
- Le respect des citations [n] dépend du modèle : un petit modèle peut parfois les oublier.
- Sur un serveur avec un vrai GPU, les temps seraient de quelques secondes. Le code ne change pas.