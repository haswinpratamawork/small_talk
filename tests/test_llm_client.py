import unittest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch, Mock
import sys
from pathlib import Path
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.brilargelanguagemodel import BRILargeLanguageModel


class TestBRILargeLanguageModel(unittest.TestCase):
    """Test cases for BRILargeLanguageModel"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.url = os.getenv("LLAMA_URL", "https://api.example.com/v1/chat")
        self.api_key = os.getenv("LLAMA_API_KEY", "test_api_key_123")
        self.llm_client = BRILargeLanguageModel(
            url=self.url,
            api_key=self.api_key
        )
        self.test_messages = [
            {"role": "system", "content": "You are a helpful assistant"},
            {"role": "user", "content": "Hello"}
        ]
    
    def test_initialization(self):
        """Test that client initializes correctly"""
        self.assertEqual(self.llm_client.url, self.url)
        self.assertEqual(self.llm_client.api_key, self.api_key)
        self.assertIsNone(self.llm_client.proxy)
    
    def test_initialization_with_proxy(self):
        """Test initialization with proxy"""
        proxy = os.getenv("LLAMA_PROXY", "http://proxy.example.com:8080")
        client = BRILargeLanguageModel(
            url=self.url,
            api_key=self.api_key,
            proxy=proxy
        )
        self.assertEqual(client.proxy, proxy)
    
    @patch('app.services.brilargelanguagemodel.requests.post')
    def test_create_response_success(self, mock_post):
        """Test successful synchronous response creation"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "data": {
                "llm_answer": "Hello! How can I help you today?"
            }
        }
        mock_post.return_value = mock_response
        
        result = self.llm_client.create_response(
            messages=self.test_messages,
            sampling_params={"temperature": 0.7}
        )
        
        self.assertIsNotNone(result)
        self.assertIn("llm_answer", result)
        self.assertEqual(result["llm_answer"], "Hello! How can I help you today?")
        
        # Verify API call
        mock_post.assert_called_once()
        call_args = mock_post.call_args
        self.assertEqual(call_args[0][0], self.url)
        self.assertEqual(call_args[1]["headers"]["Authorization"], self.api_key)
    
    @patch('app.services.brilargelanguagemodel.requests.post')
    def test_create_response_api_error(self, mock_post):
        """Test handling of API error response"""
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.json.return_value = {
            "error_message": "Internal server error"
        }
        mock_post.return_value = mock_response
        
        with self.assertRaises(Exception) as context:
            self.llm_client.create_response(messages=self.test_messages)
        
        self.assertIn("Internal server error", str(context.exception))
    
    @patch('app.services.brilargelanguagemodel.requests.post')
    def test_create_response_invalid_json(self, mock_post):
        """Test handling of invalid JSON response"""
        from json import JSONDecodeError
        mock_response = MagicMock()
        mock_response.status_code = 500
        mock_response.json.side_effect = JSONDecodeError("Invalid", "", 0)
        mock_response.text = "Server error occurred"
        mock_post.return_value = mock_response
        
        with self.assertRaises(Exception) as context:
            self.llm_client.create_response(messages=self.test_messages)
        
        self.assertIn("Server error occurred", str(context.exception))
    
    @patch('app.services.brilargelanguagemodel.ClientSession')
    def test_async_create_response_success(self, mock_session_class):
        """Test successful asynchronous response creation"""
        # Create mock response
        mock_response = MagicMock()
        mock_response.status = 200
        mock_response.json = AsyncMock(return_value={
            "data": {
                "llm_answer": "Hello! How can I help you today?"
            }
        })
        
        # Setup response as async context manager
        mock_response.__aenter__ = AsyncMock(return_value=mock_response)
        mock_response.__aexit__ = AsyncMock(return_value=None)
        
        # Create mock post that returns the response
        mock_post = MagicMock(return_value=mock_response)
        
        # Create mock session
        mock_session = MagicMock()
        mock_session.post = mock_post
        mock_session.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session.__aexit__ = AsyncMock(return_value=None)
        
        # Make ClientSession return our mock session
        mock_session_class.return_value = mock_session
        
        async def run_test():
            result = await self.llm_client.async_create_response(
                messages=self.test_messages,
                sampling_params={"temperature": 0.7}
            )
            
            self.assertIsNotNone(result)
            self.assertIn("llm_answer", result)
            self.assertEqual(result["llm_answer"], "Hello! How can I help you today?")
        
        asyncio.run(run_test())
    
    @patch('app.services.brilargelanguagemodel.ClientSession')
    def test_async_create_response_api_error(self, mock_session_class):
        """Test async handling of API error"""
        # Create mock response with error
        mock_response = MagicMock()
        mock_response.status = 500
        mock_response.json = AsyncMock(return_value={
            "error_message": "Internal server error"
        })
        
        # Setup response as async context manager
        mock_response.__aenter__ = AsyncMock(return_value=mock_response)
        mock_response.__aexit__ = AsyncMock(return_value=None)
        
        # Create mock post that returns the error response
        mock_post = MagicMock(return_value=mock_response)
        
        # Create mock session
        mock_session = MagicMock()
        mock_session.post = mock_post
        mock_session.__aenter__ = AsyncMock(return_value=mock_session)
        mock_session.__aexit__ = AsyncMock(return_value=None)
        
        # Make ClientSession return our mock session
        mock_session_class.return_value = mock_session

        async def run_test():
            with self.assertRaises(Exception) as context:
                await self.llm_client.async_create_response(
                    messages=self.test_messages
                )
            self.assertIn("Internal server error", str(context.exception))

        asyncio.run(run_test())
    
    @patch('app.services.brilargelanguagemodel.requests.post')
    def test_create_response_with_functions(self, mock_post):
        """Test response creation with function calling"""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "data": {
                "llm_answer": "Function called successfully"
            }
        }
        mock_post.return_value = mock_response
        
        functions = [
            {
                "name": "get_weather",
                "description": "Get weather information",
                "parameters": {"type": "object"}
            }
        ]
        
        result = self.llm_client.create_response(
            messages=self.test_messages,
            functions=functions
        )
        
        self.assertIsNotNone(result)
        call_args = mock_post.call_args
        request_body = call_args[1]["json"]
        self.assertEqual(request_body["functions"], functions)


if __name__ == '__main__':
    unittest.main()