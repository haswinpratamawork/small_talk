import unittest
from unittest.mock import patch, MagicMock, AsyncMock
import sys
from pathlib import Path
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

sys.path.insert(0, str(Path(__file__).parent.parent))

from fastapi.testclient import TestClient


class TestMainApp(unittest.TestCase):
    """Test cases for main FastAPI application"""
    
    @patch('main.Bot')
    @patch('main.AsyncDatabaseService')
    def setUp(self, mock_db_service, mock_bot):
        """Set up test client"""
        # Mock bot initialization
        mock_bot_instance = MagicMock()
        mock_bot.return_value = mock_bot_instance
        
        # Mock database service
        mock_db_instance = MagicMock()
        mock_db_service.return_value = mock_db_instance
        
        # Set environment variables for testing
        with patch.dict('os.environ', {
            'LLAMA_URL': os.getenv('LLAMA_URL', 'https://api.example.com/v1/chat'),
            'LLAMA_API_KEY': os.getenv('LLAMA_API_KEY', 'test_api_key'),
            'DB_HOST': os.getenv('DB_HOST', 'localhost'),
            'DB_USER': os.getenv('DB_USER', 'test_user'),
            'DB_PASSWORD': os.getenv('DB_PASSWORD', 'test_password'),
            'DB_NAME': os.getenv('DB_NAME', 'test_db'),
            'DB_TABLE': os.getenv('TABLE', 'test_table')
        }):
            from main import app
            self.client = TestClient(app)
    
    def test_app_initialization(self):
        """Test that FastAPI app initializes correctly"""
        with patch.dict('os.environ', {
            'LLAMA_URL': os.getenv('LLAMA_URL', 'https://api.example.com/v1/chat'),
            'LLAMA_API_KEY': os.getenv('LLAMA_API_KEY', 'test_api_key'),
            'DB_HOST': os.getenv('DB_HOST', 'localhost'),
            'DB_USER': os.getenv('DB_USER', 'test_user'),
            'DB_PASSWORD': os.getenv('DB_PASSWORD', 'test_password'),
            'DB_NAME': os.getenv('DB_NAME', 'test_db'),
            'DB_TABLE': os.getenv('TABLE', 'test_table')
        }):
            from main import app
            
            self.assertIsNotNone(app)
            self.assertEqual(app.title, "Produk Feature Service")
            self.assertEqual(app.version, "1.0.0")
    
    @patch('main.bot')
    @patch('main.AsyncDatabaseService')
    def test_health_check_healthy(self, mock_db_service, mock_bot):
        """Test health check endpoint when services are healthy"""
        # Setup mocks
        mock_bot.__bool__ = MagicMock(return_value=True)
        
        mock_db_instance = MagicMock()
        mock_db_instance.check_health = AsyncMock(return_value=True)
        mock_db_service.return_value = mock_db_instance
        
        response = self.client.get("/health")
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertIn("status", data)
        self.assertIn("db", data)
    
    def test_validation_error_handler(self):
        """Test validation error handler for invalid request"""
        invalid_data = {
            "session_id": "test_123"
            # Missing required fields
        }
        
        response = self.client.post(
            "/v1/api/chat/generate",
            json=invalid_data
        )
        
        self.assertEqual(response.status_code, 422)
        data = response.json()
        self.assertEqual(data["status_code"], 422)
        self.assertEqual(data["response_message"], "validation_error")
        self.assertIn("error_message", data)
    
    def test_invalid_endpoint(self):
        """Test calling non-existent endpoint"""
        response = self.client.get("/invalid/endpoint")
        
        self.assertEqual(response.status_code, 404)
    
    def test_request_validation_missing_session_id(self):
        """Test validation with missing session_id"""
        invalid_data = {
            "user_name": "Budi",
            "user_message": "Halo"
        }
        
        response = self.client.post(
            "/v1/api/chat/generate",
            json=invalid_data
        )
        
        self.assertEqual(response.status_code, 422)
        data = response.json()
        self.assertIn("validation_errors", data)
    
    def test_request_validation_missing_user_name(self):
        """Test validation with missing user_name"""
        invalid_data = {
            "session_id": "session_123",
            "user_message": "Halo"
        }
        
        response = self.client.post(
            "/v1/api/chat/generate",
            json=invalid_data
        )
        
        self.assertEqual(response.status_code, 422)
    
    def test_request_validation_missing_user_message(self):
        """Test validation with missing user_message"""
        invalid_data = {
            "session_id": "session_123",
            "user_name": "Budi"
        }
        
        response = self.client.post(
            "/v1/api/chat/generate",
            json=invalid_data
        )
        
        self.assertEqual(response.status_code, 422)
    
    def test_request_with_optional_fields(self):
        """Test request with all optional fields"""
        full_request = {
            "session_id": "session_123",
            "user_name": "Budi Santoso",
            "segment_key": "Power User",
            "user_state": "chitchat",
            "user_message": "Halo",
            "product_key": "Britama",
            "chat_history": [
                {"role": "user", "content": "Hi"},
                {"role": "assistant", "content": "Hello"}
            ]
        }
        
        response = self.client.post(
            "/v1/api/chat/generate",
            json=full_request
        )
        
        # Response code may vary, but should not be validation error
        self.assertNotEqual(response.status_code, 422)


if __name__ == '__main__':
    unittest.main()