import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATABASE_PATH = BASE_DIR / "data" / "supply_chain.db"

# JWT Settings
SECRET_KEY = os.environ.get("SECRET_KEY", "su-p-p-l-y-chain-2024-secret-key-change-me")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24  # 24 hours

# App Settings
DEBUG = os.environ.get("DEBUG", "true").lower() == "true"
CORS_ORIGINS = ["*"]  # 生产环境需修改
