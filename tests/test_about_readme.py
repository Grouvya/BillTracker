import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import Mock, patch

import Billtracker_qt as app


class AboutReadmeTests(unittest.TestCase):
    def test_screenshots_remain_in_both_readmes_but_not_about_tab(self):
        for language, filename in (("English", "README.md"), ("Georgian", "README_GE.md")):
            with self.subTest(language=language):
                readme = Path(app.resource_path(filename)).read_text(encoding="utf-8")
                self.assertIn("docs/screenshots/dashboard.png", readme)
                self.assertIn("docs/screenshots/unpaid-bills.png", readme)
                label = SimpleNamespace(setText=Mock(), adjustSize=Mock())
                window = SimpleNamespace(about_loaded=False, about_text_widget=label)
                with patch.object(app, "STRINGS", app.SafeStrings(language)):
                    app.BillTrackerWindow._load_readme(window)
                displayed = label.setText.call_args.args[0]
                self.assertNotIn("docs/screenshots/", displayed)
                self.assertNotIn("app:hide:", displayed)
                self.assertIn("https://grouvya.site/", displayed)
                self.assertTrue(window.about_loaded)


if __name__ == "__main__":
    unittest.main()
