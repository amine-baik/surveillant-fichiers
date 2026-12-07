#!/bin/bash
# Surveillant de fichiers : détecte les fichiers ajoutés, modifiés ou supprimés.
# Codes de sortie : 0 = rien n'a changé, 1 = changements, 2 = erreur

BASES="${SURVEILLANT_BASES:-$HOME/.surveillant}"   # où ranger les empreintes

aide() {
    echo "Utilisation :"
    echo "  $0 init DOSSIER       enregistre l'état du dossier"
    echo "  $0 verifier DOSSIER   compare avec l'état enregistré"
}

erreur() {
    echo "Erreur : $1" >&2
    exit 2
}

# Affiche "empreinte  chemin" pour chaque fichier du dossier $1
calculer() {
    find "$1" -path "$BASES" -prune -o -type f -exec sha256sum {} +
}

# Affiche une alerte : $1 = type, $2 = chemin
alerte() {
    # on remplace les caractères piégés dans les noms de fichiers
    echo "[$1] ${2//[[:cntrl:]]/?}"
    nb=$((nb + 1))
}

init() {
    mkdir -p "$BASES" && chmod 700 "$BASES" || erreur "impossible de créer $BASES"
    if ! calculer "$dossier" > "$base.tmp"; then
        rm -f "$base.tmp"
        erreur "certains fichiers sont illisibles"
    fi
    mv "$base.tmp" "$base" || erreur "impossible d'enregistrer"
    echo "Etat enregistré : $(wc -l < "$base") fichier(s) dans $dossier"
}

verifier() {
    [ -f "$base" ] || erreur "lance d'abord : $0 init $dossier"
    local actuel
    actuel=$(calculer "$dossier") || erreur "certains fichiers sont illisibles"

    declare -A avant apres      # tableaux : chemin -> empreinte
    nb=0

    while read -r empreinte chemin; do
        [ -n "$chemin" ] && avant["$chemin"]=$empreinte
    done < "$base"

    while read -r empreinte chemin; do
        [ -n "$chemin" ] && apres["$chemin"]=$empreinte
    done <<< "$actuel"

    for chemin in "${!apres[@]}"; do
        if [ -z "${avant["$chemin"]}" ]; then
            alerte "AJOUTE  " "$chemin"
        elif [ "${avant["$chemin"]}" != "${apres["$chemin"]}" ]; then
            alerte "MODIFIE " "$chemin"
        fi
    done

    for chemin in "${!avant[@]}"; do
        [ -z "${apres["$chemin"]}" ] && alerte "SUPPRIME" "$chemin"
    done

    if [ "$nb" -eq 0 ]; then
        echo "OK : rien n'a changé"
        exit 0
    fi
    echo "ATTENTION : $nb changement(s)"
    exit 1
}

# --- Programme principal ---
if [ $# -ne 2 ]; then
    aide
    exit 2
fi

[ -d "$2" ] || erreur "$2 n'est pas un dossier"
dossier=$(realpath "$2")
# un fichier d'empreintes par dossier surveillé
base="$BASES/$(echo "$dossier" | sha256sum | cut -c1-16).txt"

case "$1" in
    init)     init ;;
    verifier) verifier ;;
    *)        aide; exit 2 ;;
esac
