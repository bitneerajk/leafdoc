from pydantic_settings import BaseSettings
from functools import lru_cache
from typing import List


class Settings(BaseSettings):
    APP_NAME:    str  = "LeafDoc"
    APP_VERSION: str  = "1.0.0"
    APP_ENV:     str  = "development"
    DEBUG:       bool = True
    SECRET_KEY:  str  = "change-in-production"

    DATABASE_URL: str = "postgresql+asyncpg://postgres:password@localhost:5432/leafdoc_db"

    JWT_SECRET_KEY:              str = "change-jwt-key"
    JWT_ALGORITHM:               str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60
    REFRESH_TOKEN_EXPIRE_DAYS:   int = 7

    UPLOAD_DIR:          str = "uploads"
    MAX_FILE_SIZE_MB:    int = 5
    ALLOWED_EXTENSIONS:  str = "jpg,jpeg,png,webp"

    MODEL_PATH:          str   = "app/models/leafdoc_model.h5"
    MODEL_INPUT_SIZE:    int   = 224
    CONFIDENCE_THRESHOLD:float = 0.70
    LEAF_CHECK_ENABLED:  bool  = True    # reject photos with no plant leaf

    ALLOWED_ORIGINS: str = "http://localhost:3000,http://localhost:5173"

    @property
    def allowed_origins_list(self) -> List[str]:
        return [o.strip() for o in self.ALLOWED_ORIGINS.split(",")]

    @property
    def allowed_extensions_list(self) -> List[str]:
        return [e.strip().lower() for e in self.ALLOWED_EXTENSIONS.split(",")]

    @property
    def max_file_size_bytes(self) -> int:
        return self.MAX_FILE_SIZE_MB * 1024 * 1024

    class Config:
        env_file = ".env"


@lru_cache()
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
