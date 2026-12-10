"""Exercise the six dashboard pages with the bundled data."""

from pathlib import Path
import sys
import unittest

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app"
sys.path.insert(0, str(APP))


class DashboardTest(unittest.TestCase):
    def test_navigation_and_data(self):
        app = AppTest.from_file(str(APP / "main.py"), default_timeout=90).run()
        self.assertFalse(list(app.exception))
        metrics = {metric.label: metric.value for metric in app.metric}
        self.assertEqual(metrics["Total Orders"], "25,000")
        self.assertEqual(metrics["Total Vehicles Sold"], "33,134")

        pages = {
            "Sales Analysis": "State-wise Sales",
            "Vehicle Analysis": "Average Price by Category",
            "Demand Forecasting": "Vehicle / Model-Level Forecast",
            "Inventory Analytics": "Inventory Detail",
            "Business Insights": "Recommendations",
        }
        for page, section in pages.items():
            with self.subTest(page=page):
                app.sidebar.radio[0].set_value(page).run()
                self.assertFalse(list(app.exception))
                self.assertIn(section, [item.value for item in app.subheader])
                if page == "Demand Forecasting":
                    self.assertEqual(len(app.dataframe[-1].value), 6)


if __name__ == "__main__":
    unittest.main()
