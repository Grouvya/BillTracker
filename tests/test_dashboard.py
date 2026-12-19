import os
import tempfile
import unittest
from unittest.mock import patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtCore import QDate, Qt
from PyQt6.QtWidgets import QApplication, QDialog, QGroupBox, QLabel, QPushButton
from PyQt6 import sip

import Billtracker_qt as app


class DashboardTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qt = QApplication.instance() or QApplication([])

    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        manager = app.DataManager(self.directory.name)
        self.patches = [
            patch.object(app, "DataManager", return_value=manager),
            patch.object(app.BillTrackerWindow, "refresh_rates", lambda self: None),
            patch.object(app.BillTrackerWindow, "check_due_bills", lambda self: None),
        ]
        for item in self.patches:
            item.start()
        self.window = app.BillTrackerWindow()
        self.assertEqual(self.window.tabs.count(), 8)

    def tearDown(self):
        self.window.add_bill_dialog.reject()
        self.window.real_close = True
        self.window.close()
        sip.delete(self.window)
        self.qt.processEvents()
        for item in reversed(self.patches):
            item.stop()
        self.directory.cleanup()

    def test_summary_and_upcoming_bills_update(self):
        window = self.window
        currency = window.bill_currency_combo.currentText()
        self.assertTrue(currency)
        window.budget = 500
        window.unpaid_bills = [
            {"name": name, "amount": amount, "currency": currency, "category": "Housing",
             "due_date": due, "repeat_freq": "No Repeat"}
            for name, amount, due in [
                ("Later", 30.0, "2028-01-15"), ("Soon", 20.0, "2027-01-02"),
                ("Undated", 10.0, ""),
            ]
        ]
        window.update_display()
        self.assertEqual(window.budget_card_value.text(), "$500.00")
        self.assertEqual(window.total_unpaid_label.text(), "$60.00")
        self.assertEqual(window.remaining_budget_label.text(), "$440.00")
        self.assertIn("Soon", window.upcoming_list.item(0).text())
        self.assertIn("Undated", window.upcoming_list.item(2).text())
        self.assertEqual(window.upcoming_list.item(0).data(Qt.ItemDataRole.UserRole)["name"], "Soon")
        window.unpaid_bills.clear()
        window.update_display()
        self.assertEqual(window.upcoming_list.item(0).text(), app.STRINGS["no_upcoming_bills"])

    def test_quick_add_validates_and_saves_from_dialog(self):
        window = self.window
        window.tabs.setCurrentIndex(2)
        window.quick_add_bill()
        self.qt.processEvents()
        self.assertEqual(window.tabs.currentIndex(), 0)
        self.assertTrue(window.add_bill_dialog.isVisible())
        window.bill_name_input.setText("Example bill")
        window.bill_amount_input.setText("-1")
        with patch.object(app.QMessageBox, "warning") as warning:
            window.add_bill()
        warning.assert_called_once()
        self.assertFalse(window.unpaid_bills)
        self.assertTrue(window.add_bill_dialog.isVisible())

        window.bill_amount_input.setText("12.50")
        with patch.object(app.QMessageBox, "information"):
            window.add_bill()
        self.assertFalse(window.add_bill_dialog.isVisible())
        self.assertEqual(window.unpaid_bills[0]["name"], "Example bill")
        self.assertEqual(window.unpaid_bills[0]["amount"], 12.5)
        self.assertEqual(window.data_manager.load_data()["unpaid_bills"][0]["name"], "Example bill")
        self.assertEqual(window.bill_name_input.text(), "")

    def test_calendar_shortcut_prefills_date_and_opens_dialog(self):
        due = QDate(2028, 3, 10)
        self.window.handle_calendar_double_click(due)
        self.qt.processEvents()
        self.assertTrue(self.window.add_bill_dialog.isVisible())
        self.assertEqual(self.window.bill_date_input.date(), due)

    def test_currency_preferences_override_defaults(self):
        window = self.window
        expected = {
            code: next(key for key, value in window.currencies.items() if value["code"] == code)
            for code in ("EUR", "GBP", "USD")
        }
        data = {"budget_currency": "EUR", "bill_currency": "GBP", "summary_currency": "USD"}
        with patch.object(window.data_manager, "load_data", return_value=data):
            window.restore_currency_preferences()
        self.assertEqual(window.budget_currency_combo.currentText(), expected["EUR"])
        self.assertEqual(window.bill_currency_combo.currentText(), expected["GBP"])
        self.assertEqual(window.summary_currency_combo.currentText(), expected["USD"])

    def test_cancel_and_nested_dialogs(self):
        window = self.window
        window.open_add_bill_dialog()
        self.qt.processEvents()
        window.bill_name_input.setText("Unsaved")
        window.bill_amount_input.setText("10")
        currency = next(key for key, value in window.currencies.items() if value["code"] == "EUR")
        with patch.object(app, "CurrencySelectorDialog") as selector:
            selector.return_value.exec.return_value = QDialog.DialogCode.Accepted
            selector.return_value.get_selected_currency.return_value = currency
            window.open_currency_search(window.bill_currency_combo)
        self.assertIs(selector.call_args.args[0], window.add_bill_dialog)
        self.assertEqual(window.bill_currency_combo.currentText(), currency)

        with patch.object(app, "CategoryManagerDialog") as categories:
            categories.return_value.exec.return_value = QDialog.DialogCode.Accepted
            categories.return_value.get_data.return_value = ["Example category"]
            window.manage_categories()
        self.assertIs(categories.call_args.args[0], window.add_bill_dialog)
        self.assertNotEqual(window.bill_category_combo.findText("Example category"), -1)
        window.add_bill_dialog.reject()
        self.assertFalse(window.add_bill_dialog.isVisible())
        self.assertEqual(window.unpaid_bills, [])

    def test_upcoming_dates_limit_and_details(self):
        window = self.window
        currency = window.bill_currency_combo.currentText()
        window.unpaid_bills = [
            {"name": name, "amount": 1.0, "currency": currency, "due_date": due}
            for name, due in [
                ("Invalid", "2027-02-31"), ("Missing", ""), ("Later", "2027-03-01"),
                ("Soon", "2027-01-01"), ("Next", "2027-01-02"), ("Third", "2027-01-03"),
            ]
        ]
        window.update_display()
        self.assertEqual(window.upcoming_list.count(), 5)
        self.assertEqual(window.upcoming_list.item(0).data(Qt.ItemDataRole.UserRole)["name"], "Soon")
        self.assertEqual(window.upcoming_list.item(4).data(Qt.ItemDataRole.UserRole)["name"], "Invalid")
        with patch.object(app, "BillDetailsDialog") as details:
            details.return_value.exec.return_value = QDialog.DialogCode.Rejected
            window.upcoming_list.itemClicked.emit(window.upcoming_list.item(0))
        self.assertEqual(details.call_args.args[1]["name"], "Soon")
        self.assertFalse(details.call_args.args[3])

    def test_dashboard_retains_support_and_export_actions(self):
        support = next(group for group in self.window.dashboard_tab.findChildren(QGroupBox)
                       if group.title() == app.STRINGS["group_support_data"])
        labels = [label.text() for label in support.findChildren(QLabel)]
        buttons = [button.text() for button in support.findChildren(QPushButton)]
        self.assertTrue(any("https://grouvya.site/" in text for text in labels))
        self.assertIn(app.STRINGS["btn_export_csv"], buttons)
        self.assertIn(app.STRINGS["btn_export_pdf"], buttons)


if __name__ == "__main__":
    unittest.main()
