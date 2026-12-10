# Extraction PDF : problèmes rencontrés et limites

Documents testés : rapports publics de la Cour des comptes (politique de recherche et d'innovation, stratégie nationale pour l'IA).
Outil : `pdfplumber`.

| Problème observé | Solution appliquée | Limite restante |
| --- | --- | --- |
| Pages en 2 colonnes lues ligne par ligne, de gauche à droite : les phrases des deux colonnes sont mélangées | Découpage de la page en deux moitiés (`crop`), lues l'une après l'autre | L'ordre reste imparfait quand un graphique coupe la page en deux (haut gauche, bas gauche, puis haut droite...). La méthode suppose une mise en page en 2 colonnes |
| Infographies, schémas et graphiques détectés comme des tableaux (faux positifs) | Filtre `est_vrai_tableau` : au moins 2 lignes, 2 colonnes et 50 % de cellules remplies | Seuil choisi à la main, à ajuster selon les documents |
| Texte des graphiques (étiquettes inclinées) lu lettre par lettre : bruit dans le texte | Les zones de tableaux et de graphiques sont retirées avant la lecture du texte (`outside_bbox`) | Les vrais tableaux sont extraits à part pour éviter les doublons |
| Chiffres des graphiques non lus (ce sont des dessins, pas du texte) | Aucune | Information perdue. Piste : modèle multimodal capable de lire les images |
| Ligatures (« fi », « ffi ») encodées avec des caractères spéciaux non reconnus | Table de remplacement (`LIGATURES`) dans `nettoyer_texte` | Certaines ligatures sont perdues par le PDF lui-même (« inecient », « diusées ») |
| Mots coupés en fin de ligne (« dévelop- / pement ») | Expression régulière qui recolle les mots coupés entre deux minuscules | Les mots composés coupés sur un tiret peuvent être mal recollés |
| Mots collés (« rechercheet », « depuis2022 ») dus au texte justifié | Aucune | Quelques mots collés subsistent |
| En-têtes et notes de bas de page coupés par la séparation des colonnes (« L'INNOVA » / « VATION ») | Aucune | Peu de texte concerné, impact faible sur la recherche |
| En-têtes de tableaux éclatés sur plusieurs lignes et décalés d'une colonne | Suppression des lignes et colonnes vides ; conversion en Markdown | En-têtes encore difficiles à lire. Pistes : outils spécialisés (Docling, Camelot) ou reformatage par un LLM |

## Risque principal

Une erreur d'extraction peut devenir une erreur de chiffre dans la réponse, ou un chiffre associé au mauvais sujet.
C'est pourquoi chaque morceau extrait garde sa **source et son numéro de page** : toute réponse du RAG doit pouvoir être vérifiée dans le document d'origine.
L'évaluation (étape 5) mesurera si ces limites dégradent réellement la qualité des réponses.
