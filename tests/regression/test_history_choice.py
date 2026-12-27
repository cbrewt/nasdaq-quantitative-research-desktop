"""Exercise the real Qt confirmation, including cancellation and scoping."""
import os
import sys
import unittest
from datetime import date
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import QApplication, QMessageBox
from nasdaq_research.presentation.main_window import Window, ScreeningRequest


class HistoryChoice(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.window = Window()
        self.addCleanup(self.window.close)

    def snapshot(self, symbol="ROC", strict=True, year=2026):
        match = SimpleNamespace(security=SimpleNamespace(ticker=symbol))
        self.window.snapshot = (ScreeningRequest(1, 10, 10, strict),
                                (date(year, 12, 24),), None, (match,))

    def test_explicit_choice_does_not_carry_forward(self):
        self.snapshot()
        for label, wanted in [("Use available history", True),
                              ("Require listing day", False), ("cancel", None)]:
            def click():
                dialog = self.app.activeModalWidget()
                button = next((b for b in dialog.buttons() if b.text() == label), None)
                if button:
                    button.click()
                else:
                    dialog.reject()
            QTimer.singleShot(0, click)
            self.assertIs(self.window.confirm_history(), wanted)

    def test_other_scans_have_the_normal_confirmation(self):
        with patch.object(QMessageBox, "question", return_value=QMessageBox.StandardButton.Yes) as question:
            for args in [("RAVE", True, 2026), ("ROC", False, 2026), ("ROC", True, 2029)]:
                self.snapshot(*args)
                self.assertIs(self.window.confirm_history(), False)
            self.assertEqual(question.call_count, 3)


if __name__ == "__main__":
    unittest.main()
