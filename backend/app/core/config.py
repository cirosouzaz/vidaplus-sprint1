from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    frontend_url: str = "http://localhost:5173"
    openai_api_key: str = ""
    database_url: str = "postgresql+asyncpg://vidaplus:vidaplus@localhost:5432/vidaplus"
    secret_key: str = "dev-secret-change-me"
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()
