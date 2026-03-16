
import unittest
from unittest.mock import patch, MagicMock
from app.services import sql_generator

class TestNLToSQL(unittest.IsolatedAsyncioTestCase):
    def test_sql_extraction(self):
        text = "Here is the SQL:\n```sql\nSELECT * FROM data;\n```"
        sql = sql_generator.extract_sql_from_response(text)
        self.assertEqual(sql, "SELECT * FROM data;")

    def test_sql_validation_safety(self):
        # DROP is dangerous
        result = sql_generator.validate_sql("DROP TABLE users;", ["users"])
        self.assertFalse(result["valid"])
        self.assertIn("forbidden", result["error"].lower())

    def test_sql_validation_select_only(self):
        # DELETE is not allowed
        result = sql_generator.validate_sql("DELETE FROM users;", ["users"])
        self.assertFalse(result["valid"])
        self.assertIn("forbidden", result["error"].lower())

if __name__ == "__main__":
    unittest.main()
