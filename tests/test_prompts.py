import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.prompts.loadyaml import load_prompts


class TestPrompts(unittest.TestCase):
    """Test cases for prompt loading and formatting"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.prompts = load_prompts()
    
    def test_load_prompts_returns_dict(self):
        """Test that load_prompts returns a dictionary"""
        self.assertIsInstance(self.prompts, dict)
    
    def test_chitchat_prompt_exists(self):
        """Test that CHITCHAT_SYSTEM_PROMPT exists"""
        self.assertIn("CHITCHAT_SYSTEM_PROMPT", self.prompts)
        self.assertIsInstance(self.prompts["CHITCHAT_SYSTEM_PROMPT"], str)
        self.assertGreater(len(self.prompts["CHITCHAT_SYSTEM_PROMPT"]), 0)
    
    def test_small_talk_prompt_exists(self):
        """Test that SMALL_TALK_SYSTEM_PROMPT exists"""
        self.assertIn("SMALL_TALK_SYSTEM_PROMPT", self.prompts)
        self.assertIsInstance(self.prompts["SMALL_TALK_SYSTEM_PROMPT"], str)
        self.assertGreater(len(self.prompts["SMALL_TALK_SYSTEM_PROMPT"]), 0)
    
    def test_sql_query_exists(self):
        """Test that SQL_QUERY exists"""
        self.assertIn("SQL_QUERY", self.prompts)
        self.assertIsInstance(self.prompts["SQL_QUERY"], str)
        self.assertIn("SELECT", self.prompts["SQL_QUERY"])
    
    def test_chitchat_prompt_has_placeholders(self):
        """Test that chitchat prompt has expected placeholders"""
        prompt = self.prompts["CHITCHAT_SYSTEM_PROMPT"]
        
        # Check for key placeholders
        self.assertIn("{user_name}", prompt)
        self.assertIn("{user_segment}", prompt)
    
    def test_small_talk_prompt_has_placeholders(self):
        """Test that small talk prompt has expected placeholders"""
        prompt = self.prompts["SMALL_TALK_SYSTEM_PROMPT"]
        
        # Check for key placeholders
        self.assertIn("{user_name}", prompt)
        self.assertIn("{user_segment}", prompt)
        self.assertIn("{product_type}", prompt)
        self.assertIn("{product_segment}", prompt)
        self.assertIn("{product_knowledge}", prompt)
    
    def test_chitchat_prompt_formatting(self):
        """Test that chitchat prompt can be formatted correctly"""
        prompt = self.prompts["CHITCHAT_SYSTEM_PROMPT"]
        
        formatted = prompt.format(
            user_name="Budi Santoso",
            user_segment="Power User"
        )
        
        self.assertNotIn("{user_name}", formatted)
        self.assertNotIn("{user_segment}", formatted)
        self.assertIn("Budi Santoso", formatted)
        self.assertIn("Power User", formatted)
    
    def test_small_talk_prompt_formatting(self):
        """Test that small talk prompt can be formatted correctly"""
        prompt = self.prompts["SMALL_TALK_SYSTEM_PROMPT"]
        
        formatted = prompt.format(
            user_name="Budi Santoso",
            user_segment="Power User",
            product_type="Britama",
            product_segment="Tabungan",
            product_knowledge={"definisi": "Produk simpanan"}
        )
        
        self.assertNotIn("{user_name}", formatted)
        self.assertNotIn("{product_type}", formatted)
        self.assertIn("Budi Santoso", formatted)
        self.assertIn("Britama", formatted)
    
    def test_sql_query_formatting(self):
        """Test that SQL query can be formatted correctly"""
        query = self.prompts["SQL_QUERY"]
        
        formatted = query.format(table="produk_bri")
        
        self.assertNotIn("{table}", formatted)
        self.assertIn("produk_bri", formatted)
        self.assertIn("WHERE varian_produk = %s", formatted)
    
    def test_chitchat_prompt_contains_bahasa_indonesia(self):
        """Test that chitchat prompt mentions Bahasa Indonesia"""
        prompt = self.prompts["CHITCHAT_SYSTEM_PROMPT"]
        self.assertIn("Bahasa Indonesia", prompt)
    
    def test_small_talk_prompt_contains_bri(self):
        """Test that small talk prompt mentions BRI"""
        prompt = self.prompts["SMALL_TALK_SYSTEM_PROMPT"]
        self.assertIn("BRI", prompt)
    
    def test_chitchat_prompt_addressing_rules(self):
        """Test that chitchat prompt has proper addressing rules"""
        prompt = self.prompts["CHITCHAT_SYSTEM_PROMPT"]
        
        # Should mention Pak/Ibu addressing
        self.assertIn("Pak", prompt)
        self.assertIn("Ibu", prompt)
    
    def test_small_talk_prompt_softselling_structure(self):
        """Test that small talk prompt has softselling structure"""
        prompt = self.prompts["SMALL_TALK_SYSTEM_PROMPT"]
        
        # Should mention stages
        self.assertIn("STAGE", prompt)
    
    def test_prompts_file_exists(self):
        """Test that prompts.yaml file exists"""
        prompts_file = Path(__file__).parent.parent / "app" / "prompts" / "prompts.yaml"
        self.assertTrue(prompts_file.exists())
    
    def test_load_prompts_no_exception(self):
        """Test that loading prompts doesn't raise exception"""
        try:
            prompts = load_prompts()
            self.assertIsNotNone(prompts)
        except Exception as e:
            self.fail(f"load_prompts() raised {type(e).__name__}: {e}")


if __name__ == '__main__':
    unittest.main()
