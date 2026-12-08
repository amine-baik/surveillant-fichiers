import unittest

from phishing import analyser, ressemble_a_marque, verdict


def note(url):
    return verdict(analyser(url)[0])


class TestSites(unittest.TestCase):
    def test_sites_surs(self):
        for url in ("https://www.google.com", "https://ameli.fr/compte",
                    "https://github.com/amine-baik"):
            self.assertEqual(note(url), "PROBABLEMENT SUR", url)

    def test_sites_dangereux(self):
        for url in (
            "http://paypa1.com/login",
            "http://192.168.1.1/compte/verifier",
            "https://www.paypal.com@arnaque.ru/login",
            "http://g00gle-securite.xyz",
        ):
            self.assertEqual(note(url), "DANGEREUX", url)


class TestMarques(unittest.TestCase):
    def test_vraie_marque(self):
        self.assertIsNone(ressemble_a_marque("google.com"))
        self.assertIsNone(ressemble_a_marque("accounts.google.com"))

    def test_imitation(self):
        self.assertEqual(ressemble_a_marque("paypa1.com"), "paypal")
        self.assertEqual(ressemble_a_marque("paypal-securite.com"), "paypal")


class TestSignaux(unittest.TestCase):
    def test_arobase(self):
        self.assertIn("@", " ".join(analyser("http://vrai.com@faux.com")[1]).lower() and "@")
        _, raisons = analyser("http://bon.com@mechant.com")
        self.assertTrue(any("@" in r for r in raisons))

    def test_ip(self):
        _, raisons = analyser("http://203.0.113.5/login")
        self.assertTrue(any("IP" in r for r in raisons))

    def test_adresse_vide(self):
        risque, _ = analyser("http://")
        self.assertEqual(risque, 100)

    def test_sans_schema(self):
        # doit marcher même sans http:// devant
        self.assertEqual(note("paypa1.com/login"), "DANGEREUX")


if __name__ == "__main__":
    unittest.main()
