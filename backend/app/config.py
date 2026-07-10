import os
from dotenv import load_dotenv
from typing import List

BASE = os.path.dirname(os.path.dirname(__file__))
load_dotenv(os.path.join(BASE, '..', '.env'))

class Settings:
    DATA_DIR: str = os.getenv('DATA_DIR', os.path.join(BASE, '..', 'data'))
    CORS_ORIGINS: List[str] = os.getenv('CORS_ORIGINS', 'http://localhost:3000').split(',')
    SUPABASE_URL: str = os.getenv('SUPABASE_URL', '')
    SUPABASE_KEY: str = os.getenv('SUPABASE_KEY', '')
    EMBEDDING_MODEL: str = os.getenv('EMBEDDING_MODEL', 'sentence-transformers/all-MiniLM-L6-v2')
    OPENAI_API_KEY: str = os.getenv('OPENAI_API_KEY', '')


settings = Settings()
