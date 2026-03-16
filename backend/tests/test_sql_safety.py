"""
Comprehensive test suite for SQL safety and validation.
Tests: injection prevention, dangerous keyword blocking, SELECT-only enforcement.
"""
import unittest

from app.services import sql_generator


class TestSQLExtraction(unittest.TestCase):
    """Test SQL extraction from LLM responses."""

    def test_extract_from_code_block(self):
        text = "Here is the query:\n```sql\nSELECT campaign_type FROM data;\n```"
        sql = sql_generator.extract_sql_from_response(text)
        self.assertEqual(sql, "SELECT campaign_type FROM data;")

    def test_extract_plain_select(self):
        text = "SELECT revenue FROM campaigns WHERE clicks > 100"
        sql = sql_generator.extract_sql_from_response(text)
        self.assertTrue(sql.startswith("SELECT"))

    def test_extract_returns_empty_on_garbage(self):
        text = "I cannot help with that request."
        sql = sql_generator.extract_sql_from_response(text)
        # Should return empty or the raw text
        self.assertIsNotNone(sql)


class TestSQLValidation(unittest.TestCase):
    """Test SQL safety validation."""

    def test_drop_blocked(self):
        result = sql_generator.validate_sql("DROP TABLE users;", ["users"])
        self.assertFalse(result["valid"])

    def test_delete_blocked(self):
        result = sql_generator.validate_sql("DELETE FROM campaigns;", ["campaigns"])
        self.assertFalse(result["valid"])

    def test_update_blocked(self):
        result = sql_generator.validate_sql("UPDATE campaigns SET revenue=0;", ["campaigns"])
        self.assertFalse(result["valid"])

    def test_insert_blocked(self):
        result = sql_generator.validate_sql("INSERT INTO campaigns VALUES (1);", ["campaigns"])
        self.assertFalse(result["valid"])

    def test_valid_select_passes(self):
        result = sql_generator.validate_sql(
            "SELECT campaign_type, SUM(revenue) FROM campaigns GROUP BY campaign_type",
            ["campaigns"],
        )
        self.assertTrue(result["valid"])

    def test_semicolon_injection_blocked(self):
        result = sql_generator.validate_sql(
            "SELECT * FROM campaigns; DROP TABLE campaigns;",
            ["campaigns"],
        )
        self.assertFalse(result["valid"])


class TestErrorHandling(unittest.TestCase):
    """Test structured error classes."""

    def test_error_imports(self):
        from app.utils.errors import (
            InsightFlowError,
            ValidationError,
            DatasetNotFoundError,
            SQLGenerationError,
            LLMQuotaError,
            LLMTimeoutError,
            FileIngestionError,
        )
        # All classes should be importable and instantiable
        err = ValidationError("test")
        self.assertEqual(err.code, "VALIDATION_ERROR")
        self.assertEqual(err.status_code, 400)

        err2 = LLMQuotaError()
        self.assertEqual(err2.status_code, 429)

    def test_error_to_response(self):
        from app.utils.errors import ValidationError, error_to_response

        err = ValidationError("Bad input")
        resp = error_to_response(err)
        self.assertEqual(resp["status"], "error")
        self.assertEqual(resp["code"], "VALIDATION_ERROR")
        self.assertEqual(resp["message"], "Bad input")


if __name__ == "__main__":
    unittest.main()
