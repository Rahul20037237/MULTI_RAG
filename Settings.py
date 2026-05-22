from pydantic_settings import BaseSettings
from pydantic import ConfigDict


class Settings(BaseSettings):
    model_config = ConfigDict(env_file=".env", extra="ignore")
    
    MODEL_NAME: str = "llama-3.3-70b-versatile"
    API: str = ""
    TOken_size: int = 512
    Supabase_api: str = ""
    Supabase_url: str = ""
    SUPABASE_URL: str = ""
    SUPABASE_KEY: str = ""
    SUPABASE_service_role: str = ""  # Service role key for backend operations (bypasses RLS)
    SUPABASE_BUCKET: str = "Beaker"


settings = Settings()
