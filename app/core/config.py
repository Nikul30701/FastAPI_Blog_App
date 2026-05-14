from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding='utf-8',
        case_sensitive=False,
        extra="ignore",                    # Ignore unknown env vars
        env_nested_delimiter="__",
    )

    # Database
    # PostgreSQL connection settings
    postgres_host: str = "localhost"
    postgres_port: int = 5433
    postgres_db: str = "FastAPI_Blog_App"
    postgres_user: str = "postgres"
    postgres_password: str = ""
    
    @property
    def database_url(self) -> str:
        return f"postgresql://{self.postgres_user}:{self.postgres_password}@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"


    # JWT
    secret_key: str
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # APP
    app_name: str = "Blog"
    app_version: str= "1.0.0"
    debug: bool= False
    environment: str=  "production"

    # Rate Limiting
    rate_limit_per_minute: int = 60

    @property
    def is_development(self) -> bool:
        return self.environment == "development"


@lru_cache()
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
