from dotenv import load_dotenv
import os

load_dotenv()

LLM_CONFIG = {
    'url': os.getenv("LLAMA_URL"),
    'api_key': os.getenv("LLAMA_API_KEY"),
}

DB_CONFIG = {
    'connection':
        {'host': os.getenv("DB_HOST"),
        'database': os.getenv("DB_NAME"),
        'user': os.getenv("DB_USER"),
        'password': os.getenv("DB_PASSWORD"),
        'port': os.getenv("DB_PORT"),},
    'table': os.getenv("TABLE")
    
}