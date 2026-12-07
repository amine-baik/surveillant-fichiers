#!/bin/bash
# Teste surveillant.sh dans un dossier temporaire

script="$(dirname "$(realpath "$0")")/surveillant.sh"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export SURVEILLANT_BASES="$tmp/bases"
d="$tmp/mon dossier"
mkdir "$d"
echo "un" > "$d/a.txt"
echo "deux" > "$d/b [1].txt"
ok=0
ko=0

# verif NOM CODE_ATTENDU TEXTE_ATTENDU COMMANDE...
verif() {
    nom=$1; code=$2; texte=$3
    shift 3
    sortie=$(bash "$script" "$@" 2>&1)
    if [ $? -eq "$code" ] && [[ "$sortie" == *"$texte"* ]]; then
        echo "OK : $nom"; ok=$((ok + 1))
    else
        echo "KO : $nom -> $sortie"; ko=$((ko + 1))
    fi
}

verif "verifier sans init"  2 "lance d'abord"      verifier "$d"
verif "init"                0 "2 fichier(s)"       init "$d"
verif "rien n'a changé"     0 "rien n'a changé"    verifier "$d"
echo "pirate" >> "$d/b [1].txt"
verif "fichier modifié"     1 "[MODIFIE ]"         verifier "$d"
echo "virus" > "$d/c.txt"
verif "fichier ajouté"      1 "[AJOUTE  ]"         verifier "$d"
rm "$d/a.txt"
verif "fichier supprimé"    1 "[SUPPRIME]"         verifier "$d"
verif "3 changements"       1 "3 changement(s)"    verifier "$d"
verif "nouvel init"         0 "2 fichier(s)"       init "$d"
verif "tout est normal"     0 "rien n'a changé"    verifier "$d"
verif "dossier inexistant"  2 "pas un dossier"     init "$tmp/rien"
verif "sans paramètre"      2 "Utilisation"

echo "$ok OK, $ko KO"
[ "$ko" -eq 0 ]
