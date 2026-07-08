from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/portfolio_db"
    APP_NAME: str = "R&D Portfolio Intelligence API"
    API_V1_STR: str = "/api/v1"
    PROJECT_UPLOAD_DIR: str = "data/uploads"


settings = Settings()
