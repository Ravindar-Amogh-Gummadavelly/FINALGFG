"""
Test suite for API endpoints using FastAPI TestClient.
Tests: health, suggestions, upload, query validation, feedback.
"""
import sys
import os
import unittest

# Ensure backend is on path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


class TestHealthEndpoint(unittest.TestCase):
    """Test the /api/health endpoint."""

    def test_health_returns_200(self):
        response = client.get("/api/health")
        self.assertEqual(response.status_code, 200)

    def test_health_has_status(self):
        response = client.get("/api/health")
        data = response.json()
        self.assertIn("status", data)
        self.assertIn(data["status"], ("healthy", "ok"))

    def test_health_has_gemini_status(self):
        response = client.get("/api/health")
        data = response.json()
        self.assertIn("gemini_configured", data)


class TestSuggestionsEndpoint(unittest.TestCase):
    """Test the /api/suggestions endpoint."""

    def test_suggestions_returns_200(self):
        response = client.get("/api/suggestions")
        self.assertEqual(response.status_code, 200)

    def test_suggestions_has_list(self):
        response = client.get("/api/suggestions")
        data = response.json()
        self.assertIn("suggestions", data)
        self.assertIsInstance(data["suggestions"], list)
        self.assertGreater(len(data["suggestions"]), 0)


class TestUploadEndpoint(unittest.TestCase):
    """Test the /api/upload-csv endpoint."""

    def test_upload_rejects_non_csv(self):
        from io import BytesIO

        response = client.post(
            "/api/upload-csv",
            files={"file": ("test.txt", BytesIO(b"hello"), "text/plain")},
        )
        self.assertEqual(response.status_code, 400)

    def test_upload_accepts_csv(self):
        from io import BytesIO

        csv_data = b"id,name,value\n1,Alice,100\n2,Bob,200"
        response = client.post(
            "/api/upload-csv",
            files={"file": ("test.csv", BytesIO(csv_data), "text/csv")},
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["status"], "success")
        self.assertEqual(data["row_count"], 2)


class TestQueryEndpoint(unittest.TestCase):
    """Test the /api/query endpoint."""

    def test_query_requires_body(self):
        response = client.post("/api/query", json={})
        # Should fail with 422 (validation error) since 'query' is required
        self.assertIn(response.status_code, (400, 422))


class TestFeedbackEndpoint(unittest.TestCase):
    """Test the /api/feedback endpoint."""

    def test_feedback_accepts_positive(self):
        response = client.post(
            "/api/feedback",
            json={
                "insight_text": "Great insight about revenue",
                "is_positive": True,
                "conversation_id": "test_conv_001",
            },
        )
        self.assertEqual(response.status_code, 200)

    def test_feedback_accepts_negative(self):
        response = client.post(
            "/api/feedback",
            json={
                "insight_text": "Bad insight about ROI",
                "is_positive": False,
                "conversation_id": "test_conv_002",
            },
        )
        self.assertEqual(response.status_code, 200)


if __name__ == "__main__":
    unittest.main()
