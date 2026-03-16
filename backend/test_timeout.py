
import asyncio
import unittest
from unittest.mock import patch, MagicMock
import sys
import os

# Add backend to path - more robust discovery
current_dir = os.path.dirname(os.path.abspath(__file__))
backend_root = current_dir if os.path.basename(current_dir) == 'backend' else current_dir
if backend_root not in sys.path:
    sys.path.insert(0, backend_root)

from app.services import llm_service, sql_generator

class TestTimeout(unittest.IsolatedAsyncioTestCase):
    async def test_sql_timeout(self):
        # Mock model.generate_content_async to never return (or sleep a long time)
        mock_model = MagicMock()
        async def slow_response(*args, **kwargs):
            await asyncio.sleep(60)
            return MagicMock(text="SELECT 1")
        
        mock_model.generate_content_async = slow_response
        
        with patch('app.services.llm_service._get_model', return_value=mock_model):
            # Test direct llm_service call
            print("Testing llm_service.generate_sql timeout...")
            result = await llm_service.generate_sql("prompt", "query")
            print(f"Result: {result}")
            self.assertTrue(result.startswith("ERROR_TIMEOUT"))

    async def test_sql_generator_error_handling(self):
        # Mock llm_service to return a timeout error string
        with patch('app.services.llm_service.generate_sql', return_value="ERROR_TIMEOUT: too slow"):
            print("Testing sql_generator error handling...")
            result = await sql_generator.generate_sql("query")
            print(f"Result error: {result['error']}")
            self.assertIn("ERROR_TIMEOUT", result['error'])

if __name__ == "__main__":
    unittest.main()
