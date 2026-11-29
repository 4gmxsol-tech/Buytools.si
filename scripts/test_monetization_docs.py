"""Ensure advertising is limited to the owner-approved guide article units and is disclosed."""
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AD_HOST = "bicea.org"
ALLOWED_AD_PREFIX = "guides"


class AdvertisingScopeTests(unittest.TestCase):
    def test_legacy_ad_runtime_and_build_injector_are_absent(self):
        self.assertFalse((ROOT / "assets" / "buytools-ads.js").exists())
        self.assertFalse((ROOT / "scripts" / "inject_ads.py").exists())
        workflow = (ROOT / ".github" / "workflows" / "pages.yml").read_text(encoding="utf-8")
        self.assertNotIn("inject_ads.py", workflow)
        self.assertNotIn("Adsterra", workflow)

    def test_ad_code_only_appears_on_guide_articles(self):
        found = 0
        for page in ROOT.rglob("*.html"):
            rel = page.relative_to(ROOT).parts
            html = page.read_text(encoding="utf-8").lower()
            if f"https://{AD_HOST}/" in html:
                found += 1
                self.assertEqual(rel[0], ALLOWED_AD_PREFIX, f"ad code outside guides: {page.relative_to(ROOT)}")
                self.assertNotEqual(page.relative_to(ROOT).as_posix(), "guides/index.html")
        self.assertGreater(found, 0)
        for forbidden in ("buytools-ad-consent", "popunder", "smartlink"):
            for page in ROOT.rglob("*.html"):
                self.assertNotIn(forbidden, page.read_text(encoding="utf-8").lower(), page.name)

    def test_policy_documents_describe_the_advertising(self):
        policy = (ROOT / "privacy" / "index.html").read_text(encoding="utf-8").lower()
        readme = (ROOT / "README.md").read_text(encoding="utf-8").lower()
        monetization = (ROOT / "MONETIZATION.md").read_text(encoding="utf-8").lower()
        self.assertIn("adsterra", policy)
        self.assertIn(AD_HOST, policy)
        self.assertIn("adsterra", readme)
        self.assertIn("enabled adsterra advertising on the guide articles", monetization)


if __name__ == "__main__":
    unittest.main()
