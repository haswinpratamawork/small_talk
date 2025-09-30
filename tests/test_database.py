import unittest
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch, PropertyMock
import sys
from pathlib import Path
from dotenv import load_dotenv
import os

# Load environment variables from .env file
load_dotenv()

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.services.asyncdatabase import AsyncDatabaseService
from fastapi import HTTPException


class TestAsyncDatabaseService(unittest.TestCase):
    """Test cases for AsyncDatabaseService"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.config = {
            "connection": {
                "host": os.getenv("DB_HOST", "localhost"),
                "user": os.getenv("DB_USER", "test_user"),
                "password": os.getenv("DB_PASSWORD", "test_password"),
                "database": os.getenv("DB_NAME", "test_db")
            },
            "table": os.getenv("TABLE", "test_table")
        }
        self.db_service = AsyncDatabaseService(self.config)
    
    def test_initialization(self):
        """Test that service initializes correctly"""
        self.assertEqual(self.db_service.conn_config["host"], os.getenv("DB_HOST", "localhost"))
        self.assertEqual(self.db_service.table, os.getenv("TABLE", "test_table"))
        self.assertIsNotNone(self.db_service.config)
    
    def test_get_connection_success(self):
        """Test successful database connection"""
        mock_conn = AsyncMock()
        
        async def run_test():
            with patch('app.services.asyncdatabase.aiomysql.connect', new_callable=AsyncMock) as mock_connect:
                mock_connect.return_value = mock_conn
                
                conn = await self.db_service.get_connection()
                self.assertIsNotNone(conn)
                mock_connect.assert_called_once_with(
                    host=os.getenv("DB_HOST", "localhost"),
                    user=os.getenv("DB_USER", "test_user"),
                    password=os.getenv("DB_PASSWORD", "test_password"),
                    db=os.getenv("DB_NAME", "test_db")
                )
        
        asyncio.run(run_test())
    
    def test_get_connection_failure(self):
        """Test database connection failure"""
        async def run_test():
            with patch('app.services.asyncdatabase.aiomysql.connect', new_callable=AsyncMock) as mock_connect:
                mock_connect.side_effect = Exception("Connection failed")
                
                conn = await self.db_service.get_connection()
                self.assertIsNone(conn)
        
        asyncio.run(run_test())
    
    def test_check_health_success(self):
        """Test health check with successful connection"""
        mock_conn = AsyncMock()
        mock_conn.ensure_closed = AsyncMock()
        
        async def run_test():
            with patch('app.services.asyncdatabase.aiomysql.connect', new_callable=AsyncMock) as mock_connect:
                mock_connect.return_value = mock_conn
                
                result = await self.db_service.check_health()
                self.assertTrue(result)
        
        asyncio.run(run_test())
    
    def test_check_health_failure(self):
        """Test health check with failed connection"""
        async def run_test():
            with patch('app.services.asyncdatabase.aiomysql.connect', new_callable=AsyncMock) as mock_connect:
                mock_connect.side_effect = Exception("Connection failed")
                
                result = await self.db_service.check_health()
                self.assertFalse(result)
        
        asyncio.run(run_test())
    
    def test_search_success(self):
        """Test successful product search"""
        async def run_test():
            # Create mock cursor
            mock_cursor = AsyncMock()
            mock_cursor.fetchall = AsyncMock(return_value=[{
                "jenis_produk": "Tabungan",
                "definisi": "Produk simpanan",
                "syarat_pembukaan": "KTP",
                "bunga": "2%",
                "fitur": "Gratis biaya admin"
            }])
            mock_cursor.execute = AsyncMock()
            mock_cursor.__aenter__ = AsyncMock(return_value=mock_cursor)
            mock_cursor.__aexit__ = AsyncMock(return_value=None)
            
            # Create mock connection
            mock_conn = AsyncMock()
            mock_conn.cursor = MagicMock(return_value=mock_cursor)
            mock_conn.__aenter__ = AsyncMock(return_value=mock_conn)
            mock_conn.__aexit__ = AsyncMock(return_value=None)
            
            with patch.object(self.db_service, 'get_connection', new_callable=AsyncMock) as mock_get_conn:
                mock_get_conn.return_value = mock_conn
                
                result = await self.db_service.search("Britama")
                self.assertIsNotNone(result)
                self.assertIsInstance(result, list)
                self.assertEqual(len(result), 1)
                self.assertEqual(result[0]["jenis_produk"], "Tabungan")
        
        asyncio.run(run_test())
    
    def test_search_not_found(self):
        """Test product search with no results"""
        async def run_test():
            # Create mock cursor
            mock_cursor = AsyncMock()
            mock_cursor.fetchall = AsyncMock(return_value=[])
            mock_cursor.execute = AsyncMock()
            mock_cursor.__aenter__ = AsyncMock(return_value=mock_cursor)
            mock_cursor.__aexit__ = AsyncMock(return_value=None)
            
            # Create mock connection
            mock_conn = AsyncMock()
            mock_conn.cursor = MagicMock(return_value=mock_cursor)
            mock_conn.__aenter__ = AsyncMock(return_value=mock_conn)
            mock_conn.__aexit__ = AsyncMock(return_value=None)
            
            with patch.object(self.db_service, 'get_connection', new_callable=AsyncMock) as mock_get_conn:
                mock_get_conn.return_value = mock_conn
                
                result = await self.db_service.search("NONEXISTENT")
                self.assertIsNone(result)
        
        asyncio.run(run_test())
    
    def test_search_connection_failure(self):
        """Test search with database connection failure"""
        async def run_test():
            with patch.object(self.db_service, 'get_connection', new_callable=AsyncMock) as mock_get_conn:
                mock_get_conn.return_value = None
                
                with self.assertRaises(HTTPException) as context:
                    await self.db_service.search("Britama")
                self.assertEqual(context.exception.status_code, 500)
        
        asyncio.run(run_test())
    
    def test_search_query_failure(self):
        """Test search with query execution failure"""
        async def run_test():
            # Create mock cursor that raises exception on execute
            mock_cursor = AsyncMock()
            mock_cursor.execute = AsyncMock(side_effect=Exception("Query failed"))
            mock_cursor.__aenter__ = AsyncMock(return_value=mock_cursor)
            mock_cursor.__aexit__ = AsyncMock(return_value=None)
            
            # Create mock connection
            mock_conn = AsyncMock()
            mock_conn.cursor = MagicMock(return_value=mock_cursor)
            mock_conn.__aenter__ = AsyncMock(return_value=mock_conn)
            mock_conn.__aexit__ = AsyncMock(return_value=None)
            
            with patch.object(self.db_service, 'get_connection', new_callable=AsyncMock) as mock_get_conn:
                mock_get_conn.return_value = mock_conn
                
                with self.assertRaises(HTTPException) as context:
                    await self.db_service.search("Britama")
                self.assertEqual(context.exception.status_code, 500)
        
        asyncio.run(run_test())


if __name__ == '__main__':
    unittest.main()