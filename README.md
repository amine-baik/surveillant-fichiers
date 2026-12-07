# Surveillant de fichiers

Script Bash qui détecte les fichiers **ajoutés, modifiés ou supprimés** dans un dossier, grâce à leurs empreintes SHA-256. C'est le principe des outils de contrôle d'intégrité comme AIDE ou Tripwire.

## Utilisation

```bash
bash surveillant.sh init mon_dossier       # enregistre l'état
bash surveillant.sh verifier mon_dossier   # cherche les changements
```

Codes de sortie : `0` rien n'a changé, `1` changements détectés, `2` erreur.

## Tests

```bash
bash tests.sh
```

## Limites

- Il faut lancer la vérification soi-même (ou avec `cron`).
- Seul le contenu est vérifié, pas les permissions.
- Un pirate qui a accès au compte peut aussi modifier les empreintes, rangées dans `~/.surveillant`. Pour un vrai serveur, il faut les garder sur une autre machine.
