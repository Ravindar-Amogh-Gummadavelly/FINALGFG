"""
Comprehensive test suite for InsightFlow AI data ingestion & cleaning.
Tests: type inference, null handling, funnel validation, column normalization.
"""
import unittest
from unittest.mock import patch
import pandas as pd
import io

from app.services import data_ingestion


class TestTypeInference(unittest.TestCase):
    """Test the infer_data_types function."""

    def test_numeric_columns_detected(self):
        df = pd.DataFrame({"revenue": [100.5, 200.3], "clicks": [10, 20]})
        result = data_ingestion.infer_data_types(df)
        self.assertIn(result["revenue"], ("FLOAT", "INTEGER"))
        self.assertEqual(result["clicks"], "INTEGER")

    def test_string_columns_detected(self):
        df = pd.DataFrame({"name": ["Alice", "Bob"], "city": ["NYC", "LA"]})
        result = data_ingestion.infer_data_types(df)
        self.assertEqual(result["name"], "STRING")
        self.assertEqual(result["city"], "STRING")

    def test_date_column_detected(self):
        df = pd.DataFrame({"date_col": ["2024-01-01", "2024-02-15"]})
        result = data_ingestion.infer_data_types(df)
        self.assertEqual(result["date_col"], "DATETIME")

    def test_empty_column_defaults_to_string(self):
        df = pd.DataFrame({"empty": [None, None]})
        result = data_ingestion.infer_data_types(df)
        self.assertEqual(result["empty"], "STRING")


class TestSemanticMetadata(unittest.TestCase):
    """Test the classify_semantic_metadata function."""

    def test_dimensions_and_measures(self):
        df = pd.DataFrame({
            "campaign_type": ["A", "B", "C"],
            "revenue": [100.0, 200.0, 300.0],
            "clicks": [10, 20, 30],
        })
        type_map = {"campaign_type": "STRING", "revenue": "FLOAT", "clicks": "INTEGER"}
        meta = data_ingestion.classify_semantic_metadata(df, type_map)

        self.assertIn("campaign_type", meta["dimensions"])
        self.assertIn("revenue", meta["measures"])

    def test_date_columns_classified(self):
        df = pd.DataFrame({"date": ["2024-01-01"], "val": [10]})
        type_map = {"date": "DATETIME", "val": "INTEGER"}
        meta = data_ingestion.classify_semantic_metadata(df, type_map)
        self.assertIn("date", meta["dates"])


class TestCSVIngestion(unittest.TestCase):
    """Test the full ingest_csv pipeline."""

    @patch("app.services.database_service.create_table_from_df")
    def test_basic_csv_ingestion(self, mock_create):
        csv = b"campaign_id,revenue,clicks\nC001,1000,50\nC002,2000,100"
        result = data_ingestion.ingest_csv(csv, "test.csv")

        self.assertEqual(result["status"], "success")
        self.assertEqual(result["row_count"], 2)
        self.assertIn("schema", result)
        mock_create.assert_called_once()

    @patch("app.services.database_service.create_table_from_df")
    def test_column_names_normalized(self, mock_create):
        csv = b"Campaign ID,Revenue (USD),Click Count\n1,100,10"
        result = data_ingestion.ingest_csv(csv, "test.csv")

        col_names = [c["name"] for c in result["schema"]["columns"]]
        for name in col_names:
            self.assertFalse(" " in name, f"Column '{name}' has spaces")
            self.assertEqual(name, name.lower(), f"Column '{name}' not lowercase")

    def test_empty_csv_returns_error(self):
        result = data_ingestion.ingest_csv(b"", "empty.csv")
        self.assertEqual(result["status"], "error")

    @patch("app.services.database_service.create_table_from_df")
    def test_latin1_encoding(self, mock_create):
        csv = "name,value\nCafé,100\nNaïve,200".encode("latin-1")
        result = data_ingestion.ingest_csv(csv, "latin.csv")
        self.assertEqual(result["status"], "success")


if __name__ == "__main__":
    unittest.main()
