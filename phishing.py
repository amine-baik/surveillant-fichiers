"""Détecteur de liens piégés : analyse une adresse web et dit si elle est suspecte."""

import argparse
import ipaddress
import re
import sys
from urllib.parse import urlparse

# Grandes marques souvent imitées, et extensions à risque
MARQUES = [
    "google", "paypal", "amazon", "apple", "microsoft", "facebook", "instagram",
    "netflix", "ameli", "impots", "laposte", "orange", "free", "sfr", "bnpparibas",
    "creditagricole", "caisse-epargne", "societegenerale", "chronopost", "colissimo",
]
EXTENSIONS_RISQUE = {"zip", "mov", "xyz", "top", "tk", "ml", "ga", "cf", "gq", "club", "click"}
MOTS_APPAT = ["login", "verify", "verifier", "secure", "securite", "account", "compte",
              "update", "confirm", "signin", "banque", "password", "motdepasse", "urgent"]
# Chiffres/lettres que les pirates échangent : paypa1 -> paypal, g00gle -> google
SOSIES = str.maketrans("013457|", "oleasti")


def normaliser(url):
    """Ajoute http:// si besoin pour que l'analyse fonctionne."""
    url = url.strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", url):
        url = "http://" + url
    return url


def ressemble_a_marque(domaine):
    """Renvoie la marque imitée si le domaine y ressemble sans être la vraie, sinon None."""
    sans_ext = domaine.rsplit(".", 1)[0].split(".")[-1]   # partie principale
    simplifie = sans_ext.translate(SOSIES)
    for marque in MARQUES:
        if marque in domaine.split("."):
            return None   # c'est le vrai domaine de la marque
        # sosie exact (paypa1), ou marque collée à d'autres mots (paypal-securite)
        if simplifie == marque or (marque in simplifie and sans_ext != marque):
            return marque
    return None


def analyser(url):
    """Renvoie (risque sur 100, liste de raisons)."""
    raisons = []
    details = urlparse(normaliser(url))
    hote = (details.hostname or "").lower()
    if not hote:
        return 100, ["Adresse illisible"]

    # 1. Adresse IP au lieu d'un nom (facebook.com -> 203.0.113.5)
    try:
        ipaddress.ip_address(hote)
        raisons.append(("Adresse IP au lieu d'un nom de site", 40))
    except ValueError:
        pass

    # 2. Un @ dans l'URL : tout ce qui est avant est ignoré par le navigateur
    if "@" in details.netloc:
        raisons.append(("Caractère @ qui cache la vraie destination", 45))

    # 3. Sous-domaine qui imite une marque (paypal.arnaque.com)
    morceaux = hote.split(".")
    if len(morceaux) > 3:
        raisons.append((f"Beaucoup de sous-domaines ({len(morceaux)} niveaux)", 15))

    # 4. Domaine qui ressemble à une marque connue
    marque = ressemble_a_marque(hote)
    if marque:
        raisons.append((f"Imite peut-être la marque « {marque} »", 50))

    # 5. Adresse en punycode (xn--) : cache des lettres étrangères qui trompent l'œil
    if "xn--" in hote:
        raisons.append(("Adresse déguisée (caractères trompeurs)", 35))

    # 6. Beaucoup de tirets, souvent signe d'arnaque
    if hote.count("-") >= 3:
        raisons.append(("Beaucoup de tirets dans l'adresse", 15))

    # 7. Extension à risque
    extension = morceaux[-1] if len(morceaux) > 1 else ""
    if extension in EXTENSIONS_RISQUE:
        raisons.append((f"Extension « .{extension} » souvent utilisée par les arnaques", 25))

    # 8. Mots qui créent un sentiment d'urgence ou de sécurité
    adresse_complete = (hote + details.path).lower()
    trouves = [m for m in MOTS_APPAT if m in adresse_complete]
    if trouves:
        raisons.append((f"Mots qui attirent l'attention : {', '.join(trouves[:3])}", 15))

    # 9. Pas de HTTPS
    if details.scheme == "http":
        raisons.append(("Connexion non chiffrée (http au lieu de https)", 10))

    # 10. Adresse très longue
    if len(url) > 75:
        raisons.append((f"Adresse très longue ({len(url)} caractères)", 10))

    risque = min(sum(points for _, points in raisons), 100)
    return risque, [texte for texte, _ in raisons]


def verdict(risque):
    if risque >= 60:
        return "DANGEREUX"
    if risque >= 30:
        return "SUSPECT"
    return "PROBABLEMENT SUR"


def examiner(url):
    risque, raisons = analyser(url)
    lignes = [f"{url}", f"  Risque  : {risque}/100 ({verdict(risque)})"]
    for raison in raisons:
        lignes.append(f"   - {raison}")
    if not raisons:
        lignes.append("   - Aucun signe suspect")
    return "\n".join(lignes)


def main():
    p = argparse.ArgumentParser(description="Analyse une adresse web et dit si elle est suspecte.")
    p.add_argument("url", nargs="*", help="une ou plusieurs adresses à analyser")
    p.add_argument("--fichier", help="fichier avec une adresse par ligne")
    args = p.parse_args()

    urls = list(args.url)
    if args.fichier:
        try:
            with open(args.fichier, encoding="utf-8", errors="replace") as f:
                urls += [ligne.strip() for ligne in f if ligne.strip()]
        except OSError as erreur:
            sys.exit(f"Impossible de lire {args.fichier} : {erreur.strerror}")
    if not urls:
        p.error("donne au moins une adresse, ou un fichier avec --fichier")

    dangereux = False
    for url in urls:
        print(examiner(url))
        print()
        if verdict(analyser(url)[0]) == "DANGEREUX":
            dangereux = True
    sys.exit(1 if dangereux else 0)


if __name__ == "__main__":
    main()
