from dataclasses import dataclass
from functools import lru_cache
from io import BytesIO
from time import monotonic

import discord
from PIL import Image, ImageDraw, ImageFont

from core.config import ROOT
from ui.panels import divider, emoji


LIVE_SECONDS = 300
POLL_SECONDS = 5
CARD_FILENAME = 'santa-stats.png'
TITLES = {
    'balance': ('Balance', 'Wallet Balance', 'cane'),
    'bank': ('Bank', 'Bank Balance', 'treasure'),
    'profile': ('Profile', 'Player Profile', 'crown'),
    'stats': ('Stats', 'Player Stats', 'star'),
    'gamestats': ('Game Stats', 'Game Stats', 'gift'),
}


@dataclass(frozen=True)
class CardData:
    value: str
    caption: str
    details: tuple[tuple[str, str], ...]
    progress: int | None = None


@dataclass
class LiveCard:
    command: str
    message: discord.Message
    data: CardData
    expires_at: float


def card_data(command, row):
    if command in ('balance', 'bank'):
        coins, bank = row['coins'], row['bank']
        total = ('Total', f'{coins + bank:,}')
        if command == 'balance':
            return CardData(f'{coins:,}', 'Candy Canes', (('Bank', f'{bank:,}'), total))
        return CardData(f'{bank:,}', 'Candy Canes', (('Wallet', f'{coins:,}'), total))

    games, wins, xp, gifts = (row[key] for key in ('games', 'wins', 'xp', 'gifts'))
    level = 1 + xp // 100
    if command == 'profile':
        progress = xp % 100
        return CardData(
            f'Level {level:,}', row['title'].strip() or 'Little Elf',
            (('Total XP', f'{xp:,}'), ('Next Level', f'{progress} / 100')),
            progress,
        )
    if command == 'stats':
        return CardData(
            f'{xp:,}', 'Experience points',
            (('Level', f'{level:,}'), ('Gifts Recovered', f'{gifts:,}')),
        )
    return CardData(
        f'{wins / games:.0%}' if games else '—', 'Win rate',
        (('Played', f'{games:,}'), ('Won', f'{wins:,}'), ('Gifts', f'{gifts:,}')),
    )


@lru_cache(maxsize=64)
def font(size, bold=False):
    name = 'DejaVuSans-Bold.ttf' if bold else 'DejaVuSans.ttf'
    try:
        return ImageFont.truetype(name, size)
    except OSError:
        return ImageFont.load_default(size=size)


def fit_text(draw, position, value, size, maximum_width, color, *, bold=False):
    face = font(size, bold)
    while size > 12 and draw.textlength(value, font=face) > maximum_width:
        size -= 2
        face = font(size, bold)
    if draw.textlength(value, font=face) > maximum_width:
        while value and draw.textlength(value + '…', font=face) > maximum_width:
            value = value[:-1]
        value += '…'
    draw.text(position, value, font=face, fill=color)


@lru_cache(maxsize=5)
def card_icon(name):
    with Image.open(ROOT / 'assets/emojis' / f'{name}.png') as source:
        artwork = source.convert('RGBA')
    artwork.thumbnail((101, 101), Image.Resampling.LANCZOS)
    return artwork


def render_card(command, data):
    _, heading, icon_name = TITLES[command]
    gold = command not in ('balance', 'bank')
    background = '#241b20' if gold else '#24171e'
    panel = '#34262a' if gold else '#351f29'
    border = '#6c5040' if gold else '#643346'
    accent = '#f3c786' if gold else '#ff9bac'

    image = Image.new('RGBA', (720, 265))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((1, 1, 718, 263), radius=23, fill=background, outline=border, width=2)
    draw.rounded_rectangle((539, 33, 689, 166), radius=18, fill=panel, outline=border)
    for x in (555, 577, 599, 621, 643):
        draw.line((x, 149, x + 34, 48), fill='#4c372f' if gold else '#4c3038')

    icon = card_icon(icon_name)
    image.alpha_composite(icon, (614 - icon.width // 2, 99 - icon.height // 2))
    draw.text((32, 28), heading.upper(), font=font(22, True), fill=accent)
    fit_text(draw, (27, 59), data.value, 74, 490, '#fff5ee', bold=True)
    caption_width = 170 if data.progress is not None else 490
    fit_text(draw, (33, 150), data.caption, 22, caption_width, '#ecd6d3')
    if data.progress is not None:
        draw.rounded_rectangle((220, 159, 444, 165), radius=3, fill='#49333a')
        if data.progress:
            end = 220 + round(224 * data.progress / 100)
            draw.rounded_rectangle((220, 159, end, 165), radius=3, fill=accent)

    draw.line((32, 196, 688, 196), fill=border)
    for index, (label, value) in enumerate(data.details):
        x = 33 + index * 168
        draw.text((x, 209), label.upper(), font=font(11, True), fill=accent)
        fit_text(draw, (x, 225), value, 20, 148, '#fff5ee', bold=True)
    draw.text((687, 231), 'ALTER', font=font(12, True), fill=accent, anchor='ra')
    return image


def stats_embed(bot, command, data):
    title, _, icon = TITLES[command]
    view = discord.ui.LayoutView(timeout=None)
    view.add_item(discord.ui.Container(
        discord.ui.TextDisplay(f'# {emoji(bot, icon)} {title}'),
        discord.ui.TextDisplay('-# A special bot for the winter season.'),
        divider(),
        discord.ui.MediaGallery(discord.MediaGalleryItem(
            f'attachment://{CARD_FILENAME}', description=f'{title} card',
        )),
        discord.ui.TextDisplay('-# Dev by Alter Devs - Shivam'),
        accent_colour=0x9E2539 if command in ('balance', 'bank') else 0xD7AD54,
    ))
    image = BytesIO()
    render_card(command, data).save(image, format='PNG')
    image.seek(0)
    return view, discord.File(image, filename=CARD_FILENAME)


async def open_stats_card(ctx, command, row):
    key = (ctx.channel.id, ctx.author.id, command)
    data = card_data(command, row)
    cards = ctx.bot.live_stats_cards
    expires_at = monotonic() + LIVE_SECONDS
    view, file = stats_embed(ctx.bot, command, data)
    try:
        message = await ctx.send(view=view, file=file)
    finally:
        file.close()

    current = cards.get(key)
    if current is None or current.expires_at <= expires_at:
        cards[key] = LiveCard(command, message, data, expires_at)


async def refresh_stats_cards(bot):
    cards = bot.live_stats_cards
    for key, card in tuple(cards.items()):
        if cards.get(key) is not card:
            continue
        if monotonic() >= card.expires_at:
            del cards[key]
            continue
        _, user_id, _ = key
        data = card_data(card.command, bot.store.user(user_id))
        if data == card.data:
            continue

        view, file = stats_embed(bot, card.command, data)
        try:
            await card.message.edit(view=view, attachments=[file])
        except (discord.NotFound, discord.Forbidden):
            if cards.get(key) is card:
                del cards[key]
        except discord.HTTPException:
            continue
        else:
            card.data = data
        finally:
            file.close()
