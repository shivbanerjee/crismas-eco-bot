import os, random, sqlite3
from contextlib import ExitStack

import discord
from discord.ext import commands, tasks
from core.config import ROOT, DB_PATH
from db.store import Store
from ui.live_stats import POLL_SECONDS, refresh_stats_cards
from ui.panels import BELL_PATH, MENTION_BANNER, MENTION_TEXT, mention_view, send
from data.catalog import CATEGORIES

REPLACED_EMOJIS = {
    "candy", "crown", "delivery", "divider", "frost", "hashtag",
    "northpole", "quest", "sleigh", "support", "treasure", "workshop",
}


def santa_prefix(bot, message):
    content = message.content
    if not content or content.startswith('!') or content[0].isspace():
        return '!'
    name = content.split(maxsplit=1)[0]
    command = bot.get_command(name)
    if not isinstance(command, commands.HybridCommand) and name not in ('noprefix', 'np', 'team', 'teams'):
        return '!'
    guild_id = message.guild.id if message.guild is not None else 0
    return '' if bot.store.no_prefix_enabled(guild_id, message.author.id) else '!'


class Santa(commands.Bot):
    def __init__(self):
        intents=discord.Intents.default()
        intents.message_content=True
        super().__init__(command_prefix=santa_prefix, intents=intents, help_command=None, allowed_mentions=discord.AllowedMentions.none())
        legacy = ROOT / "santa.db"
        if legacy.exists() and not DB_PATH.exists():
            with sqlite3.connect(legacy) as source, sqlite3.connect(DB_PATH) as target:
                source.backup(target)
        self.store=Store(DB_PATH)
        self.emojis_custom = {}
        self.live_stats_cards = {}
    async def setup_hook(self):
     for category in CATEGORIES:
         await self.load_extension("cogs." + category.lower())
     await self.load_extension("cogs.staff")
     expected = {name for names in CATEGORIES.values() for name in names.split()}
     registered = {command.name for command in self.tree.get_commands()}
     if len(expected) != 100 or registered != expected:
         raise RuntimeError(
             f"Expected 100 slash commands, found {len(registered)}. "
             f"Missing: {sorted(expected - registered)}. "
             f"Unexpected: {sorted(registered - expected)}."
         )
     try:
         synced = await self.tree.sync()
         published = {command.name for command in synced}
         if published != expected:
             print(f"Slash sync incomplete: {len(published)}/100. Missing: {sorted(expected - published)}")
         else:
             print("Slash sync: 100/100 global commands registered.")
     except discord.HTTPException as error:
         print(f"Slash sync failed: {error}")
     await self.sync_emojis()
     self.rotate.start()
     self.refresh_stats.start()

    async def sync_emojis(self):
        try:
            application_emojis = {emoji.name: emoji for emoji in await self.fetch_application_emojis()}
        except discord.HTTPException as error:
            print(f"Emoji fetch failed: {error}")
            return

        allow_upload = os.getenv("EMOJI_SYNC", "true").strip().lower() == "true"
        for path in sorted((ROOT / "assets/emojis").glob("*.png")):
            key = f"santa_{path.stem}"
            # Discord cannot replace the image under an existing emoji ID.
            name = f"{key}_v2" if path.stem in REPLACED_EMOJIS else key
            emoji = application_emojis.get(name)
            if emoji is None and allow_upload:
                try:
                    emoji = await self.create_application_emoji(name=name, image=path.read_bytes())
                except (discord.HTTPException, OSError) as error:
                    print(f"Emoji upload failed for {name}: {error}")
            if emoji is not None:
                self.emojis_custom[key] = emoji

    @tasks.loop(seconds=POLL_SECONDS)
    async def refresh_stats(self):
        await refresh_stats_cards(self)

    @tasks.loop(seconds=45)
    async def rotate(self):
        await self.change_presence(activity=discord.Game(random.choice(['Ho Ho Ho! Merry Christmas!', 'Playing 20 Christmas Games', 'Recovering ALTER’s Lost Gifts', 'Watching over the North Pole', 'Helping little elves | /help'])))

    @rotate.before_loop
    async def before_rotate(self):
        await self.wait_until_ready()

    async def on_message(self, message):
        if message.author.bot:
            return

        if self.user and message.content.strip() in (self.user.mention, f"<@!{self.user.id}>"):
            await self.send_mention_card(message.channel)
            return

        await self.process_commands(message)

    async def send_mention_card(self, channel):
        with ExitStack() as stack:
            files = {}
            for key, path in (("banner", MENTION_BANNER), ("bell", BELL_PATH)):
                try:
                    file = discord.File(path, filename=path.name)
                except OSError:
                    continue
                stack.callback(file.close)
                files[key] = file
            if files:
                try:
                    await channel.send(
                        view=mention_view(banner="banner" in files, bell="bell" in files),
                        files=list(files.values()),
                    )
                    return
                except discord.NotFound:
                    return
                except discord.HTTPException as error:
                    if error.status not in (400, 403, 413):
                        raise

        try:
            await channel.send(view=mention_view())
        except (discord.Forbidden, discord.NotFound):
            return
        except discord.HTTPException as error:
            if error.status != 400:
                raise
            try:
                await channel.send(MENTION_TEXT)
            except (discord.Forbidden, discord.NotFound):
                return

    async def on_ready(self):
        print(f'ALTER ready: {self.user} | {len(self.commands)} commands')

    async def on_command_error(self, ctx, error):
        if isinstance(error, commands.CommandNotFound):
            attempted = (ctx.prefix or "!") + (ctx.invoked_with or "")
            attempted = attempted.replace("`", "ˋ")
            if len(attempted) > 80:
                attempted = attempted[:79] + "…"
            await send(
                ctx,
                "Ho ho ho! Caught you!",
                "Trying to sneak a made-up command past ALTER? 🎄\n"
                f"`{attempted}` isn't in my workshop.",
                icon="hoho",
            )
            return
        print(repr(error))
        await ctx.send('Ho Ho Ho! Something went wrong. Please try again.')

    async def close(self):
        self.rotate.cancel()
        self.refresh_stats.cancel()
        self.live_stats_cards.clear()
        await super().close()
        self.store.db.close()
