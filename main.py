import os
from core.bot import Santa

if __name__ == "__main__":
    token = os.getenv("DISCORD_TOKEN")
    if not token: raise SystemExit("Set DISCORD_TOKEN in .env first.")
    Santa().run(token)
