# Conversion txt vers csv

Convertit les fichiers texte "ETAT DE PREPARATION DES DOSSIERS DE COMMANDE PAR ECLATEMENT" en CSV.

## Utilisation

1. Depose les fichiers `.txt` a convertir dans le dossier `a_traiter/`
2. Double-clique sur `convertir.sh` (ou lance `python3 convert_to_csv.py` depuis le terminal)
3. Les fichiers `.csv` correspondants sont generes dans `csv_genere/`

## Fonctionnement

- Le fichier texte est en colonnes a largeur fixe, delimitees par `!`. Le script repere les positions des colonnes via la ligne separatrice `!---------+...`
- Chaque article occupe deux lignes sources (Colis / UC), reprises telles quelles dans le CSV
- Les fichiers multi-pages sont geres : l'entete (titre, dossier, fournisseur, entetes de colonnes) n'est repris qu'une seule fois, les pages suivantes sont fusionnees
- Les virgules dans les designations (ex: "5,8%") sont remplacees par des points pour eviter tout decalage de colonnes a l'ouverture dans LibreOffice/Excel

## Colonne "Code reference fournisseur"

Si le fichier `REF FOUR ARTICLE .xLSx` est present a la racine, le script y cherche pour chaque article (colonne `NARTEF`) et le fournisseur du dossier (colonne `NFOUEF`) la reference correspondante (colonne `REFAEF`), ajoutee en fin de CSV avec `Code Four` et `Numero de dossier`.

Necessite le module `openpyxl` (`pip install --user openpyxl`). Sans ce fichier ou ce module, la colonne reste vide.
