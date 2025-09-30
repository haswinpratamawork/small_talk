import aiomysql
from typing import List, Dict, Any, Optional
from fastapi import HTTPException

from app.prompts.loadyaml import load_prompts

class AsyncDatabaseService:
    def __init__(self, config: Dict)->None:
        self.conn_config = config["connection"]
        self.table = config["table"]
        self.config = load_prompts()

    async def get_connection(self)->None:
        try:
            return await aiomysql.connect(
                host=self.conn_config["host"],
                user=self.conn_config["user"],
                password=self.conn_config["password"],
                db=self.conn_config["database"]
            )
        except Exception as e:
            print(f"Error connecting to MySQL: {e}")
            return None

    async def check_health(self) -> bool:
        conn = await self.get_connection()
        if conn:
            await conn.ensure_closed()
            return True
        return False

    async def search(self, varian_produk: str) -> str | None:
        conn = await self.get_connection()
        if not conn:
            raise HTTPException(status_code=500, detail="Database connection failed")
        try:
            async with conn.cursor(aiomysql.DictCursor) as cursor:
                await cursor.execute(
                    self.config['SQL_QUERY'].format(table=self.table),
                    (varian_produk,)
                )
                results = await cursor.fetchall()
                return results if results else None
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Database query failed: {e}")
        finally:
            conn.close()
