from pydantic_settings import BaseSettings, SettingsConfigDict
from pydantic import SecretStr

class Settings(BaseSettings):
    secret_key: SecretStr
    debug: bool
    db_name: str
    db_user: str
    db_password: SecretStr
    db_host: str
    db_port: str

    jwt_access_lifetime_mins: int = 60

    throttle_rate_user: str = "5/min"
    throttle_rate_anon: str = "2/min"

    groq_api_key: str

    model_config= SettingsConfigDict(env_file= ".env")

settings= Settings()