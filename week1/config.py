import os
from dataclasses import dataclass
from pathlib import Path
from dotenv import load_dotenv

ENV_PATH = Path(__file__).parent.parent / ".env"
load_dotenv(ENV_PATH)

@dataclass(frozen = True)
class settings:
    groq_api_key: str | None
    model_name: str
    max_tokens: int
    
    @property
    def has_api_key(self) -> bool:
        return self.groq_api_key is not None
    
def _clean(value: str | None):
    if value is None:
        return None
    value = value.strip()
    if not value or value.startswith('your_'):
        return None
    return value

def get_settings():
    return settings(
        groq_api_key=_clean(os.getenv("GROQ_API_KEY")),
        model_name=_clean(os.getenv("MODEL_NAME")) or "llama3-70b-8192",
        max_tokens=int(os.getenv("MAX_TOKENS") or 1024)
    )
    
settings = get_settings()
print(f'Loaded settings: {settings}')

def require_api_key():
    if not settings.has_api_key:
        raise RuntimeError(
            'GROQ_API_KEY is not set in the environment, please set it in the .env file'
        )
    return settings.groq_api_key
