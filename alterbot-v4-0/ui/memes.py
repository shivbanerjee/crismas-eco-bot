import random
from io import BytesIO

import discord
from PIL import Image, ImageDraw

from ui.live_stats import card_icon, fit_text, font
from ui.panels import divider, emoji


TEMPLATES = (
    ('santa', 'ONE MORE SLEIGH TRIP', 'Three hours later: still wrapping gifts.'),
    ('elf', 'ME AFTER ONE /WORK SHIFT', 'Time to spend it all on cookies.'),
    ('cane', 'THE CANDY CANE ECONOMY', 'My portfolio is mostly peppermint.'),
    ('reindeer', 'ALTER SAID QUICK DELIVERY', 'The reindeer heard scenic route.'),
    ('gift', 'ME OPENING ONE GIFT', 'Okay, just one more.'),
    ('snow', 'WHEN IT FINALLY SNOWS', 'Suddenly every meeting is a snowball fight.'),
)


def wrap_caption(draw, text):
    lines = []
    line = ''
    for word in text.split():
        trial = f'{line} {word}'.strip()
        if line and draw.textlength(trial, font=font(36, True)) > 655:
            lines.append(line)
            line = word
        else:
            line = trial
    if line:
        lines.append(line)
    if len(lines) > 3:
        return [*lines[:2], ' '.join(lines[2:])]
    return lines


def render_meme(template, caption=''):
    name, title, punchline = template
    caption = ''.join(char for char in caption[:180] if char.isprintable()).strip() or punchline
    image = Image.new('RGBA', (720, 420), '#23151e')
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((14, 14, 705, 406), radius=20, fill='#3c2330', outline='#86515a', width=2)
    draw.rounded_rectangle((31, 220, 688, 386), radius=14, fill='#251923')
    fit_text(draw, (38, 35), title, 30, 644, '#ffd39a', bold=True)
    art = card_icon(name).resize((130, 130), Image.Resampling.LANCZOS)
    image.alpha_composite(art, (295, 78))
    for i, line in enumerate(wrap_caption(draw, caption)):
        fit_text(draw, (51, 247 + i * 41), line, 36, 615, '#fff5ee', bold=True)
    return image


async def send_meme(ctx, caption):
    image = BytesIO()
    render_meme(random.choice(TEMPLATES), caption).save(image, format='PNG')
    image.seek(0)
    file = discord.File(image, filename='santa-meme.png')
    view = discord.ui.LayoutView(timeout=None)
    view.add_item(discord.ui.Container(
        discord.ui.TextDisplay(f'# {emoji(ctx.bot, "elf")} ALTER Meme'),
        divider(),
        discord.ui.MediaGallery(discord.MediaGalleryItem(
            'attachment://santa-meme.png', description='A Christmas meme from ALTER.',
        )),
        discord.ui.TextDisplay('-# Dev by Alter Devs - Shivam'),
        accent_colour=0x9E2539,
    ))
    try:
        await ctx.send(view=view, file=file)
    finally:
        file.close()
