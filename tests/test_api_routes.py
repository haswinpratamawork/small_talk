import unittest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi import HTTPException
from app.api.models import RequestBody, ResponseBody, ResponseData


class TestAPIRoutes(unittest.TestCase):
    """Test cases for API routes"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.valid_request_data = {
            "session_id": "session_123",
            "user_name": "Budi Santoso",
            "segment_key": "Power User",
            "user_state": "chitchat",
            "user_message": "Halo, apa kabar?",
            "product_key": "Britama",
            "chat_history": []
        }
    
    def test_request_body_model_valid(self):
        """Test RequestBody model with valid data"""
        request = RequestBody(**self.valid_request_data)
        
        self.assertEqual(request.session_id, "session_123")
        self.assertEqual(request.user_name, "Budi Santoso")
        self.assertEqual(request.segment_key, "Power User")
        self.assertEqual(request.user_state, "chitchat")
        self.assertEqual(request.user_message, "Halo, apa kabar?")
        self.assertEqual(request.product_key, "Britama")
        self.assertEqual(request.chat_history, [])
    
    def test_request_body_model_defaults(self):
        """Test RequestBody model with default values"""
        minimal_data = {
            "session_id": "session_123",
            "user_name": "Budi",
            "user_message": "Halo"
        }
        request = RequestBody(**minimal_data)
        
        self.assertEqual(request.segment_key, "")
        self.assertEqual(request.user_state, "chitchat")
        self.assertEqual(request.product_key, "")
        self.assertEqual(request.chat_history, [])
    
    def test_response_data_model(self):
        """Test ResponseData model"""
        data = ResponseData(
            session_id="session_123",
            user_name="Budi",
            replies=["Response 1", "Response 2", "Response 3"]
        )
        
        self.assertEqual(data.session_id, "session_123")
        self.assertEqual(data.user_name, "Budi")
        self.assertEqual(len(data.replies), 3)
    
    def test_response_body_model_success(self):
        """Test ResponseBody model for success case"""
        response_data = ResponseData(
            session_id="session_123",
            user_name="Budi",
            replies=["Reply 1"]
        )
        
        response = ResponseBody(
            status_code=200,
            response_message="success",
            error_message=None,
            data=response_data
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.response_message, "success")
        self.assertIsNone(response.error_message)
        self.assertIsNotNone(response.data)
    
    def test_response_body_model_error(self):
        """Test ResponseBody model for error case"""
        response_data = ResponseData(
            session_id="session_123",
            user_name="Budi",
            replies=["Error occurred"]
        )
        
        response = ResponseBody(
            status_code=500,
            response_message="failed",
            error_message="Internal server error",
            data=response_data
        )
        
        self.assertEqual(response.status_code, 500)
        self.assertEqual(response.response_message, "failed")
        self.assertEqual(response.error_message, "Internal server error")
    
    @patch('app.api.routes.db_service')
    @patch('app.api.routes.bot')
    def test_small_talk_endpoint_success(self, mock_bot, mock_db):
        """Test successful small_talk endpoint call"""
        # Setup mocks
        mock_db.search = AsyncMock(return_value=[{
            "jenis_produk": "Tabungan",
            "definisi": "Produk simpanan",
            "syarat_pembukaan": "KTP",
            "syarat_pencairan_penutupan": "Buku tabungan",
            "bunga": "2%",
            "fitur": "Gratis admin",
            "limit": "Tidak ada",
            "biaya": "Rp 0"
        }])
        
        mock_bot.generate_multiple_responses = AsyncMock(return_value=[
            "Halo Pak Budi! Apa kabar?",
            "Hai Pak Budi! Gimana kabarnya?",
            "Selamat pagi Pak Budi!"
        ])
        
        from app.api.routes import small_talk
        
        async def run_test():
            request = RequestBody(**self.valid_request_data)
            response = await small_talk(request)
            
            # Assertions
            self.assertIsNotNone(response)
            mock_db.search.assert_called_once_with("Britama")
            mock_bot.generate_multiple_responses.assert_called_once()
        
        asyncio.run(run_test())
    
    @patch('app.api.routes.db_service')
    @patch('app.api.routes.bot')
    def test_small_talk_endpoint_product_not_found(self, mock_bot, mock_db):
        """Test small_talk endpoint when product not found"""
        mock_db.search = AsyncMock(return_value=[])
        
        from app.api.routes import small_talk
        
        async def run_test():
            request = RequestBody(**self.valid_request_data)
            response = await small_talk(request)
            
            # Should return 404 response
            self.assertEqual(response.status_code, 404)
            response_data = response.body.decode()
            self.assertIn("tidak ditemukan", response_data.lower())
        
        asyncio.run(run_test())
    
    @patch('app.api.routes.db_service')
    @patch('app.api.routes.bot')
    def test_small_talk_endpoint_bot_error(self, mock_bot, mock_db):
        """Test small_talk endpoint when bot raises error"""
        mock_db.search = AsyncMock(return_value=[{
            "jenis_produk": "Tabungan",
            "definisi": "Produk simpanan",
            "syarat_pembukaan": "KTP",
            "syarat_pencairan_penutupan": "Buku",
            "bunga": "2%",
            "fitur": "Gratis",
            "limit": "None",
            "biaya": "Rp 0"
        }])
        
        mock_bot.generate_multiple_responses = AsyncMock(
            side_effect=Exception("LLM service error")
        )
        
        from app.api.routes import small_talk
        
        async def run_test():
            request = RequestBody(**self.valid_request_data)
            response = await small_talk(request)
            
            # Should return 500 response
            self.assertEqual(response.status_code, 500)
            response_data = response.body.decode()
            self.assertIn("kendala teknis", response_data.lower())
        
        asyncio.run(run_test())
    
    @patch('app.api.routes.db_service')
    @patch('app.api.routes.bot')
    def test_small_talk_endpoint_db_error(self, mock_bot, mock_db):
        """Test small_talk endpoint when database raises error"""
        mock_db.search = AsyncMock(
            side_effect=HTTPException(status_code=500, detail="Database error")
        )
        
        from app.api.routes import small_talk
        
        async def run_test():
            request = RequestBody(**self.valid_request_data)
            response = await small_talk(request)
            
            # Should return error response
            self.assertEqual(response.status_code, 500)
        
        asyncio.run(run_test())
    
    def test_request_body_missing_required_fields(self):
        """Test RequestBody validation with missing required fields"""
        from pydantic import ValidationError
        
        invalid_data = {
            "session_id": "session_123"
            # Missing user_name and user_message
        }
        
        with self.assertRaises(ValidationError):
            RequestBody(**invalid_data)


if __name__ == '__main__':
    unittest.main()
