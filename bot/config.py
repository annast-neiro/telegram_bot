from dataclasses import dataclass
import os

from dotenv import load_dotenv

@dataclass(slots=True)
class Config:
    bot_token: str


def load_config() -> Config:
    load_dotenv()
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise RuntimeError("BOT_TOKEN is not set. Create .env file or export env var.")
    return Config(bot_token=token)
