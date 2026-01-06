from pydantic import BaseModel
from pydantic_settings import BaseSettings, SettingsConfigDict


class AzureADSettings(BaseModel):
    tenant_id: str
    application_id: str


class Settings(BaseSettings):
    azure_ad: AzureADSettings

    model_config = SettingsConfigDict(
        # env_prefix="my_prefix_",
        # # `.env.prod` takes priority over `.env`
        env_file=(".env", ".env.prod"),
        env_nested_delimiter="__",
    )


settings = Settings()
