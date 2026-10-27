from pydantic_settings import BaseSettings, SettingsConfigDict

# Класс Settings (наследуется от BaseSettings)
class Settings(BaseSettings):
    # Поля
    DB_URL: str

    JWT_SECRET_KEY: str
    JWT_ALGORITHM: str
    JWT_ACCESS_TOKEN_EXPIRE_MINUTES: int

    # Настройка конфига (говорим, что нужно брать данные из файла .env)
    model_config = SettingsConfigDict(env_file=".env")

# Экземпляр класса
settings = Settings()