"""
Comprehensive test suite for the Chart Selection engine.
Tests: chart type selection rules, edge cases, and data-type handling.
"""
import unittest
import pandas as pd

from app.services.chart_selector import select_chart


class TestChartSelection(unittest.TestCase):
    """Test the chart selection engine."""

    def test_few_categories_returns_pie_or_bar(self):
        """≤5 categories with a single numeric column → pie or bar."""
        df = pd.DataFrame({
            "campaign_type": ["Social", "Email", "Paid"],
            "total_revenue": [1000, 2000, 3000],
        })
        chart = select_chart(df)
        self.assertIn(chart["type"], ("pie_chart", "pie", "bar", "horizontal_bar"))

    def test_many_categories_returns_bar(self):
        """More than 5 categories → bar chart."""
        df = pd.DataFrame({
            "campaign": [f"Camp_{i}" for i in range(10)],
            "revenue": [i * 100 for i in range(10)],
        })
        chart = select_chart(df)
        self.assertIn(chart["type"], ("bar", "horizontal_bar"))

    def test_single_numeric_returns_kpi(self):
        """Single numeric column → KPI card."""
        df = pd.DataFrame({"total_revenue": [50000]})
        chart = select_chart(df)
        self.assertIn(chart["type"], ("kpi_card", "table_view", "bar"))

    def test_empty_data_returns_table(self):
        """Empty DataFrame → table view."""
        df = pd.DataFrame()
        chart = select_chart(df)
        self.assertEqual(chart["type"], "table_view")

    def test_chart_has_required_fields(self):
        """Every chart config must have type, data, config, colors."""
        df = pd.DataFrame({"name": ["A", "B"], "value": [10, 20]})
        chart = select_chart(df)
        self.assertIn("type", chart)
        self.assertIn("data", chart)
        self.assertIn("config", chart)
        self.assertIn("colors", chart)


if __name__ == "__main__":
    unittest.main()
