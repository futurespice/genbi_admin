from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    PROJECT_NAME: str = "Genbi Admin Panel"
    API_V1_STR: str = "/api/v1"

    # БД
    POSTGRES_USER: str = "genbi_user"
    POSTGRES_PASSWORD: str = "genbi_pass"
    POSTGRES_SERVER: str = "db"
    POSTGRES_DB: str = "genbi_db"
    POSTGRES_PORT: str = "5432"

    @property
    def DATABASE_URL(self) -> str:
        return f"postgresql+asyncpg://{self.POSTGRES_USER}:{self.POSTGRES_PASSWORD}@{self.POSTGRES_SERVER}:{self.POSTGRES_PORT}/{self.POSTGRES_DB}"
    # Безопасность
    SECRET_KEY: str = "yXrx3yt3W31I_ltVEHIQAXKrWjClYUoHabQ0-mcmatI"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 дней

    class Config:
        env_file = ".env"


settings = Settings()