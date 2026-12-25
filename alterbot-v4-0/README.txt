ALTER — Christmas Special / Alter Devs - Shivam
Python 3.11. Install once: python -m pip install --no-cache-dir -r requirements.txt
Copy .env.example to .env and set DISCORD_TOKEN. Enable Message Content Intent in Discord Developer Portal. Invite your application privately with bot and applications.commands scopes; allow Send Messages, Embed Links, Attach Files, Read Message History. Startup: python main.py. Keep santa.db between updates. Application emoji sync runs at startup; failures fall back to Unicode. Support link is preconfigured. Type / in Discord to find ALTER commands. On startup, check for "Slash sync: 100/100 global commands registered." Discord clients may take time to show updates.
V1 prototype: 100 registered commands; several game commands share a simple path-guess mechanic, logo is text clues, imposter is single-player, trade is a transfer, some social/profile/adventure commands share handlers. Not a complete implementation of all proposed mechanics. Emoji assets are cropped concept sheets and may retain backgrounds. Live Discord startup not tested.

V3: eight real Discord cogs, core configuration and lifecycle, db/store.py, data/catalog.py, services and UI. Database now data/santa.db; legacy root santa.db is copied on first launch if destination does not exist. Back up before upgrading. Existing command mechanics are unchanged, including simplified games.

V4: validates and synchronizes all 100 global slash commands at startup. The help panel and command hints use slash syntax.
