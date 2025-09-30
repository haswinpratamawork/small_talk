import unittest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch
import sys
from pathlib import Path
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.engines.bot import Bot


class TestBot(unittest.TestCase):
    """Test cases for Bot class"""
    
    @patch.dict('os.environ', {
        'LLAMA_URL': os.getenv('LLAMA_URL', 'https://api.example.com/v1/chat'),
        'LLAMA_API_KEY': os.getenv('LLAMA_API_KEY', 'test_api_key')
    })
    @patch('app.engines.bot.BRILargeLanguageModel')
    @patch('app.engines.bot.LLMGuardrails')
    @patch('app.engines.bot.load_prompts')
    def setUp(self, mock_load_prompts, mock_guardrails, mock_llm):
        """Set up test fixtures"""
        mock_load_prompts.return_value = {
            "CHITCHAT_SYSTEM_PROMPT": "You are a friendly assistant. User: {user_name}",
            "SMALL_TALK_SYSTEM_PROMPT": "You are a sales assistant. User: {user_name}, Product: {product_type}"
        }
        self.bot = Bot()
        self.test_user_name = "Budi Santoso"
    
    def test_initialization(self):
        """Test that bot initializes correctly"""
        self.assertIsNotNone(self.bot.llm_client)
        self.assertIsNotNone(self.bot.guardrails)
        self.assertIsNotNone(self.bot.prompts)
        self.assertEqual(self.bot.URL, os.getenv('LLAMA_URL', 'https://api.example.com/v1/chat'))
        self.assertEqual(self.bot.API_KEY, os.getenv('LLAMA_API_KEY', 'test_api_key'))
    
    @patch('app.engines.bot.LLM_CONFIG', {"url": None, "api_key": None})
    @patch('app.engines.bot.BRILargeLanguageModel')
    @patch('app.engines.bot.LLMGuardrails')
    @patch('app.engines.bot.load_prompts')
    def test_initialization_missing_config(self, mock_load_prompts, mock_guardrails, mock_llm):
        """Test that bot raises ValueError when config is missing"""
        mock_load_prompts.return_value = {
            "CHITCHAT_SYSTEM_PROMPT": "You are a friendly assistant. User: {user_name}",
            "SMALL_TALK_SYSTEM_PROMPT": "You are a sales assistant. User: {user_name}, Product: {product_type}"
        }
        with self.assertRaises(ValueError):
            Bot()
    
    @patch('app.engines.bot.BRILargeLanguageModel')
    @patch('app.engines.bot.LLMGuardrails')
    def test_generate_multiple_responses_first_message(self, mock_guardrails_class, mock_llm_class):
        """Test response generation for first message"""
        # Setup mocks
        mock_guardrails = MagicMock()
        mock_guardrails.check_input_safety.return_value = {
            "is_safe": True,
            "violations": [],
            "message": None
        }
        mock_guardrails.check_output_safety.return_value = {
            "is_safe": True,
            "violations": [],
            "safe_response": "Halo Pak Budi! Apa kabar hari ini?"
        }
        mock_guardrails.sanitize_response.return_value = "Halo Pak Budi! Apa kabar hari ini?"
        mock_guardrails_class.return_value = mock_guardrails
        
        mock_llm = AsyncMock()
        mock_llm.async_create_response = AsyncMock(
            return_value="Halo Pak Budi! Apa kabar hari ini?"
        )
        mock_llm_class.return_value = mock_llm
        
        # Create bot instance
        with patch.dict('os.environ', {
            'LLAMA_URL': os.getenv('LLAMA_URL', 'https://api.example.com'),
            'LLAMA_API_KEY': os.getenv('LLAMA_API_KEY', 'test_key')
        }):
            with patch('app.engines.bot.load_prompts') as mock_load:
                mock_load.return_value = {
                    "CHITCHAT_SYSTEM_PROMPT": "You are helpful. User: {user_name}",
                    "SMALL_TALK_SYSTEM_PROMPT": "Sales assistant."
                }
                bot = Bot()
                bot.llm_client = mock_llm
                bot.guardrails = mock_guardrails
        
        async def run_test():
            replies = await bot.generate_multiple_responses(
                user_name=self.test_user_name,
                chat_history=[],
                user_message="Halo",
                user_state="chitchat"
            )
            
            print("DEBUG replies:", replies)
            
            normalized = []
            for r in replies:
                if isinstance(r, dict) and "llm_answer" in r:
                    normalized.append(r["llm_answer"])
                elif isinstance(r, str):
                    normalized.append(r)
                else:
                    normalized.append(str(r))
            
            self.assertEqual(len(normalized), 3)
            self.assertTrue(all(isinstance(r, str) for r in normalized))
            mock_guardrails.check_input_safety.assert_called_once()

        asyncio.run(run_test())
    
    @patch('app.engines.bot.BRILargeLanguageModel')
    @patch('app.engines.bot.LLMGuardrails')
    def test_generate_multiple_responses_unsafe_input(self, mock_guardrails_class, mock_llm_class):
        """Test handling of unsafe input"""
        mock_guardrails = MagicMock()
        mock_guardrails.check_input_safety.return_value = {
            "is_safe": False,
            "violations": ["input_offensive_language"],
            "message": "Mohon gunakan bahasa yang sopan"
        }
        mock_guardrails_class.return_value = mock_guardrails
        
        with patch.dict('os.environ', {
            'LLAMA_URL': os.getenv('LLAMA_URL', 'https://api.example.com'),
            'LLAMA_API_KEY': os.getenv('LLAMA_API_KEY', 'test_key')
        }):
            with patch('app.engines.bot.load_prompts') as mock_load:
                mock_load.return_value = {
                    "CHITCHAT_SYSTEM_PROMPT": "You are helpful.",
                    "SMALL_TALK_SYSTEM_PROMPT": "Sales assistant."
                }
                bot = Bot()
                bot.guardrails = mock_guardrails
        
        async def run_test():
            replies = await bot.generate_multiple_responses(
                user_name=self.test_user_name,
                chat_history=[],
                user_message="anjing kamu",
                user_state="chitchat"
            )
            
            self.assertEqual(len(replies), 3)
            self.assertTrue(all(r == "Mohon gunakan bahasa yang sopan" for r in replies))
        
        asyncio.run(run_test())
    
    def test_create_variation(self):
        """Test response variation creation"""
        base_response = "Halo Pak Budi Santoso! Apa kabar hari ini?"
        
        variation = self.bot._create_variation(base_response, self.test_user_name)
        
        self.assertIsNotNone(variation)
        self.assertIsInstance(variation, str)
        self.assertIn(self.test_user_name, variation)


if __name__ == '__main__':
    unittest.main()