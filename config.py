from pydantic_settings import BaseSettings, SettingsConfigDict

# Класс Settings (наследуется от BaseSettings)
class Settings(BaseSettings):
    # Поля
    DB_URL: str

    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int

    AWS_S3_BUCKET_NAME: str
    AWS_SECRET_ACCESS_KEY: str
    AWS_ACCESS_KEY_ID: str
    AWS_S3_ENDPOINT_URL: str
    AWS_REGION: str
    AWS_EXPIRATION: int

    PRINT_PRICE_PER_PAGE: float

    # Настройка конфига (говорим, что нужно брать данные из файла .env)
    model_config = SettingsConfigDict(env_file=".env")

# Экземпляр класса
settings = Settings()