import os
import threading
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PyQt6.QtWidgets import QApplication, QTableWidget
from PyQt6.QtCore import QDate, Qt

import Billtracker_qt as app


class RefreshTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.qt = QApplication.instance() or QApplication([])

    def test_charts_use_same_converted_amount_for_total_and_category(self):
        window = SimpleNamespace(
            data_lock=threading.Lock(),
            exchange_rates={"USD": 1.0, "EUR": 2.0},
            budget=100.0,
            budget_currency_combo=SimpleNamespace(currentText=lambda: "USD"),
            unpaid_bills=[
                {"currency": "EUR", "amount": 40.0, "category": "Housing"},
                {"currency": "USD", "amount": 10.0, "category": "Housing"},
            ],
            paid_bills=[{"currency": "EUR", "amount": 20.0, "due_date": "2026-03-10"}],
            budget_chart=SimpleNamespace(set_data=Mock()),
            category_chart=SimpleNamespace(set_data=Mock()),
            trends_chart=SimpleNamespace(set_data=Mock()),
        )
        app.BillTrackerWindow.update_charts(window)
        budget = window.budget_chart.set_data.call_args.args[0]
        self.assertEqual(budget[app.STRINGS["label_unpaid_bills_chart"]], 30.0)
        self.assertEqual(sum(window.category_chart.set_data.call_args.args[0].values()), 30.0)
        window.trends_chart.set_data.assert_called_once_with({"2026-03": 10.0})

    def test_unpaid_table_marks_only_valid_past_dates_overdue(self):
        window = SimpleNamespace(
            unpaid_table=QTableWidget(0, 5),
            unpaid_bills=[
                {"name": name, "amount": 10.0, "currency": "USD", "due_date": due}
                for name, due in [("Past", "2000-01-01"), ("Future", "2999-01-01"),
                                  ("Invalid", "2000-02-31"), ("Missing", "")]
            ],
            currencies={"USD": {"symbol": "$"}},
        )
        with patch.object(app, "datetime", wraps=app.datetime) as parser:
            app.BillTrackerWindow.update_unpaid_table_view(window)
        self.assertEqual(parser.strptime.call_count, 3)
        self.assertEqual(window.unpaid_table.rowCount(), 4)
        self.assertEqual(window.unpaid_table.item(0, 0).foreground().color().name(), "#ff4d4d")
        for row in (1, 2, 3):
            self.assertNotEqual(window.unpaid_table.item(row, 0).foreground().color().name(), "#ff4d4d")
        self.assertEqual(window.unpaid_table.item(0, 0).data(Qt.ItemDataRole.UserRole)["name"], "Past")

    def test_load_refreshes_each_existing_tab_once(self):
        data = {"unpaid_bills": [], "paid_bills": [], "savings_goals": [], "budget": 0}
        window = SimpleNamespace(
            data_manager=SimpleNamespace(load_data=Mock(return_value=data)),
            session_pin=None,
            calendar_tab=SimpleNamespace(refresh_data=Mock()),
            savings_tab=SimpleNamespace(refresh_data=Mock()),
            subscription_tab=SimpleNamespace(refresh_data=Mock()),
            setUpdatesEnabled=Mock(),
        )
        app.BillTrackerWindow.load_data(window)
        for tab in (window.calendar_tab, window.savings_tab, window.subscription_tab):
            tab.refresh_data.assert_called_once_with()

    def test_unpaid_dates_are_parsed_once_per_refresh(self):
        bills = [
            {"name": str(i), "amount": 10.0, "currency": "USD", "due_date": "2000-01-01"}
            for i in range(3)
        ]
        window = SimpleNamespace(
            unpaid_table=QTableWidget(0, 5), unpaid_bills=bills,
            currencies={"USD": {"symbol": "$"}},
        )
        with patch.object(app, "safe_parse_date", wraps=app.safe_parse_date) as parse:
            app.BillTrackerWindow.update_unpaid_table_view(window)
            self.assertEqual(parse.call_count, 1)
            bills[0]["due_date"] = "2999-01-01"
            app.BillTrackerWindow.update_unpaid_table_view(window)
            self.assertEqual(parse.call_count, 3)
        self.assertNotEqual(window.unpaid_table.item(0, 0).foreground().color().name(), "#ff4d4d")
        self.assertEqual(window.unpaid_table.item(1, 0).foreground().color().name(), "#ff4d4d")

    def test_calendar_normalizes_dates_once_per_refresh(self):
        calendar = app.BillCalendarWidget()
        unpaid = [
            {"name": "First", "due_date": "2027-01-15T12:00:00"},
            {"name": "Second", "due_date": "2027-01-15T12:00:00"},
            {"name": "Invalid", "due_date": "not-a-date"},
            {"name": "Qt date", "due_date": QDate(2027, 1, 16)},
        ]
        paid = [{"name": "Paid", "paid_date": "2027-01-15T12:00:00"}]
        with patch.object(app, "datetime", wraps=app.datetime) as parser:
            calendar.set_data(unpaid, paid)
            self.assertEqual(parser.fromisoformat.call_count, 2)
            self.assertEqual(len(calendar.daily_bills["2027-01-15"]), 3)
            self.assertEqual(calendar.daily_bills["2027-01-16"][0][1]["name"], "Qt date")
            self.assertEqual(calendar.daily_bills["not-a-date"][0][1]["name"], "Invalid")
            unpaid[0]["due_date"] = "2027-01-17T12:00:00"
            calendar.set_data(unpaid, paid)
            self.assertEqual(len(calendar.daily_bills["2027-01-15"]), 2)
            self.assertEqual(calendar.daily_bills["2027-01-17"][0][1]["name"], "First")


if __name__ == "__main__":
    unittest.main()
