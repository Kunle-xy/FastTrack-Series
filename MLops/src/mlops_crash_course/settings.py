from pydantic import Field, SecretStr

from pydantic_settings import (
    BaseSettings,
    SettingsConfigDict
)


class Settings(BaseSettings):

    app_env: str 

    db_host: str 

    db_port: int = Field(
        default=5432,
        ge=1,
        le=65535
    )

    db_name: str

    db_user: str

    db_password: SecretStr

    mlflow_tracking_uri: str

    log_level: str 

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
