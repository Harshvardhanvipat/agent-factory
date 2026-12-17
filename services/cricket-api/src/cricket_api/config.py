"""Application settings, read from environment variables (12-factor config).

The same code runs on a laptop, in CI and in Kubernetes; only the environment changes.
Secrets (e.g. the Claude API key in #3) will arrive here too, never from the repo.
"""

from typing import Literal

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # env_prefix: APP_ENV sets `env`, and so on for future settings.
    # The prefix avoids clashing with unrelated variables in the container.
    model_config = SettingsConfigDict(env_prefix="APP_")

    # Only settings the code actually reads live here. A log level arrives with
    # structured logging (#15); until then uvicorn's --log-level covers it.
    env: Literal["local", "test", "dev", "prod"] = "local"
