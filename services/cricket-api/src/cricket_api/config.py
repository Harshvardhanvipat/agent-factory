"""Application settings, read from environment variables (12-factor config).

The same code runs on a laptop, in CI and in Kubernetes; only the environment changes.
Secrets (e.g. the Claude API key in #3) will arrive here too, never from the repo.
"""

from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # env_prefix: APP_ENV sets `env`, APP_LOG_LEVEL sets `log_level`, and so on.
    # The prefix avoids clashing with unrelated variables in the container.
    model_config = SettingsConfigDict(env_prefix="APP_")

    env: Literal["local", "test", "dev", "prod"] = "local"
    log_level: Literal["DEBUG", "INFO", "WARNING", "ERROR"] = "INFO"
