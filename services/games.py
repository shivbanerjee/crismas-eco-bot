import asyncio
import random

import discord

from core.config import ROOT
from data.catalog import QUESTIONS
from data.shop_items import boosted
from ui.game_cards import GAME_ART, GAME_STYLES, send_game_card
from ui.panels import send


ACTIVE = set()
PUBLIC_ROUNDS = set()
TIMEOUT = 25
WIN_PRIZE = 30
IMAGE_QUIZZES = {
    "logo": ("Which brand does this logo belong to?", (
        "nike", "mcdonalds", "spotify", "discord", "reddit", "firefox", "playstation", "youtube",
    )),
    "flag": ("Which country does this flag belong to?", (
        "finland", "romania", "japan", "canada", "brazil", "france", "germany", "sweden",
    )),
}
GIFT_GAMES = {"findgift", "savesanta"}
CHALLENGES = {
    "findgift": ("Follow the red ribbon to the branches with ornaments. Choose: hearth, mailbox, or tree.", "tree"),
    "savesanta": ("ALTER's sleigh is stuck in deep snow. Which tool should you grab: lantern, shovel, or bell?", "shovel"),
    "reindeerrace": ("Dash took 12 seconds, Holly took 9, and Comet took 11. Who won?", "holly"),
    "snowfight": ("A snowball is heading your way. To avoid it, choose: duck, wave, or clap.", "duck"),
    "cookieclicker": ("You click twice per second for 6 seconds. How many cookies do you bake?", "12"),
    "icefishing": ("Which tool makes a small fishing hole in the ice: auger, whisk, or rake?", "auger"),
    "sleighescape": ("The right trail is blocked and the middle trail loops back. Which trail do you take?", "left"),
    "catchgrinch": ("Fresh green footprints lead east. Which way do you follow: north, east, or south?", "east"),
}


async def make_round(ctx, name):
    if name in QUESTIONS:
        return random.choice(QUESTIONS[name])
    if name == "number":
        return "Guess the number from 1 to 10.", str(random.randint(1, 10))
    if name == "memory":
        digits = "".join(random.choices("123456789", k=5))
        preview = await send_game_card(ctx, "Memory", digits, "Get ready", "Memorize the digits · 4 seconds", "frost")
        await asyncio.sleep(4)
        try:
            await preview.delete()
        except discord.NotFound:
            pass
        return "Repeat the five digits.", digits
    if name == "reaction":
        await send_game_card(ctx, "Reaction", "Wait for GO!", "Get ready", "The round is about to start", "bell")
        await asyncio.sleep(random.uniform(2, 5))
        return "GO! Answer with snow.", "snow"
    return CHALLENGES[name]


def normalize(text):
    return text.casefold().strip().replace("'", "").replace("’", "")


async def game(ctx, name, mode=""):
    channel_id = ctx.channel.id
    host = ctx.author.id
    key = (channel_id, host)
    mode = mode.strip().casefold()
    if mode not in ("", "solo", "party", "multiplayer"):
        return await send(ctx, "Choose a mode", f"Use `/{name}` for solo or `/{name} mode:party` for multiplayer.")
    party = mode in ("party", "multiplayer")
    if key in ACTIVE or channel_id in PUBLIC_ROUNDS or (party and any(c == channel_id for c, _ in ACTIVE)):
        return await send(ctx, "Game already running", "Wait for the current round to finish.")
    store = ctx.bot.store
    if not store.cooldown(host, "game", 5):
        return await send(ctx, "Slow down", "Wait five seconds.")

    ACTIVE.add(key)
    if party:
        PUBLIC_ROUNDS.add(channel_id)
    try:
        banner = None
        title, icon = GAME_STYLES[name]
        if name in IMAGE_QUIZZES:
            question, answers = IMAGE_QUIZZES[name]
            answer = random.choice(answers)
            banner = ROOT / "assets/games" / name / answer / "challenge.png"
        else:
            question, answer = await make_round(ctx, name)
        instructions = (
            "Anyone can enter. Type `guess <answer>`. One try per player."
            if party else "Type your answer in chat. One try."
        )
        card_question = question
        if name == "emojipuzzle":
            card_question = "What do these emojis spell out?"
            instructions = f"### {question}\n{instructions}"
        detail = f"{TIMEOUT} SECONDS   ·   WIN {WIN_PRIZE} CANDY CANES"
        try:
            prompt = await send_game_card(
                ctx, title, card_question, "Party round" if party else "Solo round", detail, icon,
                artwork=banner, illustration=GAME_ART.get(name),
                instructions=instructions, fallback=banner is None,
            )
        except discord.Forbidden:
            if banner is None:
                raise
            return await send(ctx, title, "ALTER needs the Attach Files permission here to show the question.", icon)
        attempts = set()
        correct = normalize(answer)

        def check(message):
            if (message.author.bot or message.channel.id != channel_id
                    or message.id <= prompt.id or message.author.id in attempts):
                return False
            guess = normalize(message.content)
            if party:
                prefix, _, guess = guess.partition(" ")
                if prefix != "guess" or not guess.strip():
                    return False
            elif message.author.id != host or not guess or guess.startswith("!"):
                return False
            attempts.add(message.author.id)
            return not party or guess.strip() == correct

        winner = None
        try:
            response = await ctx.bot.wait_for("message", check=check, timeout=TIMEOUT)
            guess = normalize(response.content)
            if party or guess == correct:
                winner = response.author.id
        except asyncio.TimeoutError:
            pass

        prize = 0
        for player in attempts if party else {host}:
            won = player == winner
            if won:
                prize = boosted(store, player, "games", WIN_PRIZE)
            store.add(player, games=1, wins=int(won), coins=prize if won else 0,
                      xp=boosted(store, player, "xp", 10 if won else 2),
                      gifts=int(won and name in GIFT_GAMES))
        if winner is None:
            await send_game_card(ctx, title, f"Correct answer: {answer}", "Round over", "No Candy Canes won", icon)
        else:
            instructions = f"Winner: <@{winner}>" if party else ""
            await send_game_card(
                ctx, title, f"+{prize} Candy Canes", "Round won",
                "Added to your wallet", "gift", instructions=instructions,
            )
    finally:
        ACTIVE.discard(key)
        if party:
            PUBLIC_ROUNDS.discard(channel_id)
