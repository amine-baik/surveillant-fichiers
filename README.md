# Détecteur de liens piégés (phishing)

Outil Python qui analyse une adresse web et dit si elle est suspecte. Il cherche les pièges classiques des mails d'arnaque. Aucune bibliothèque à installer, et il ne se connecte à rien : il lit juste l'adresse.

## Utilisation

```bash
python3 phishing.py "http://paypa1.com/login"
python3 phishing.py --fichier exemples.txt
```

Code de sortie : `1` si une adresse est jugée dangereuse, `0` sinon (pratique dans un script).

## Ce qu'il repère

- Adresse IP au lieu d'un nom de site
- Caractère `@` qui cache la vraie destination
- Domaine qui imite une marque connue (`paypa1`, `g00gle`, `paypal-securite`)
- Adresse déguisée en punycode (`xn--`)
- Trop de sous-domaines ou de tirets
- Extensions à risque (`.xyz`, `.top`, `.zip`...)
- Mots d'appât (`login`, `verifier`, `urgent`...)
- Connexion non chiffrée, adresse anormalement longue

Chaque signe ajoute des points ; au-delà de 60/100, l'adresse est jugée **DANGEREUX**.

## Tests

```bash
python3 test_phishing.py
```

## Limites

L'outil se base sur l'apparence de l'adresse, pas sur le contenu du site. Une arnaque bien faite peut passer, et un vrai site peut être signalé à tort. C'est une aide à la vigilance, pas une garantie.
