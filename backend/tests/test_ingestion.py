
import unittest
from unittest.mock import patch, MagicMock
from app.services import data_ingestion

class TestIngestion(unittest.TestCase):
    @patch('app.services.database_service.create_table_from_df')
    def test_csv_cleaning(self, mock_create):
        # Using a proper CSV format
        csv_data = b"campaign_id,revenue_usd,date\n1,100,2024-01-01"
        result = data_ingestion.ingest_csv(csv_data, "test.csv")
        
        self.assertEqual(result["status"], "success")
        columns = [c["name"] for c in result["schema"]["columns"]]
        self.assertIn("campaign_id", columns)
        self.assertIn("revenue_usd", columns)
        self.assertIn("date", columns)

    def test_empty_csv(self):
        result = data_ingestion.ingest_csv(b"", "empty.csv")
        self.assertEqual(result["status"], "error")
        msg = result["message"].lower()
        self.assertTrue("empty" in msg or "decode" in msg or "failed" in msg or "error" in msg)

if __name__ == "__main__":
    unittest.main()
