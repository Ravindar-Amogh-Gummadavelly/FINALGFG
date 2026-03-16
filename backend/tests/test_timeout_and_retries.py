
import asyncio
import unittest
from unittest.mock import patch, MagicMock
from app.services import llm_service

class TestTimeoutAndRetries(unittest.IsolatedAsyncioTestCase):
    async def test_retry_on_quota_error(self):
        # Mock model to fail twice with 429 then succeed
        mock_model = MagicMock()
        
        mock_response = MagicMock()
        mock_response.text = "SELECT 1"
        
        call_count = 0
        async def mock_generate(*args, **kwargs):
            nonlocal call_count
            call_count += 1
            if call_count < 3:
                raise Exception("429 Resource has been exhausted (e.g. check quota).")
            return mock_response
            
        mock_model.generate_content_async = mock_generate
        
        with patch('app.services.llm_service._get_model', return_value=mock_model):
            with patch('asyncio.sleep', return_value=None):
                result = await llm_service.generate_sql("prompt", "query")
                self.assertEqual(result, "SELECT 1")
                self.assertEqual(call_count, 3)

    async def test_timeout_error_message(self):
        # Force a timeout by mocking generate_content_async to raise TimeoutError
        mock_model = MagicMock()
        async def timeout_fail(*args, **kwargs):
            raise asyncio.TimeoutError("Timed out")
            
        mock_model.generate_content_async = timeout_fail
        
        with patch('app.services.llm_service._get_model', return_value=mock_model):
            with patch('asyncio.sleep', return_value=None):
                result = await llm_service.generate_sql("prompt", "query")
                self.assertIn("ERROR_TIMEOUT", result)

if __name__ == "__main__":
    unittest.main()
