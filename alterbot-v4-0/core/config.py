import os
from pathlib import Path
from dotenv import load_dotenv
ROOT=Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")
SUPPORT=os.getenv('SUPPORT_URL','https://discord.gg/paxMYY8yv')
DATA=ROOT / "data"
DATA.mkdir(exist_ok=True)
DB_PATH=DATA / "santa.db"
