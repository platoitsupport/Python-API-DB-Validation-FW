from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    api_base_url: str = "http://127.0.0.1:8000"
    database_url: str = (
        "postgresql+psycopg://framework:framework@127.0.0.1:5432/framework_db"
    )
    request_timeout_seconds: float = Field(default=10, gt=0)

    @field_validator("api_base_url")
    @classmethod
    def normalize_api_base_url(cls, value: str) -> str:
        return value.rstrip("/")
