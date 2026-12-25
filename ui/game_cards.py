from io import BytesIO

import discord
from PIL import Image, ImageDraw

from ui.live_stats import card_icon, fit_text, font
from ui.panels import divider, send


GAME_STYLES = {
    'flag': ('Flag Guess', 'northpole'), 'logo': ('Logo Guess', 'star'),
    'number': ('Number Guess', 'hashtag'), 'imposter': ('Imposter', 'elf'),
    'makeword': ('Make a Word', 'quest'), 'findgift': ('Find the Gift', 'gift'),
    'savesanta': ('Save Santa', 'santa'), 'reindeerrace': ('Reindeer Race', 'reindeer'),
    'snowfight': ('Snowfight', 'snow'), 'quiz': ('Christmas Quiz', 'quest'),
    'memory': ('Memory', 'frost'), 'cookieclicker': ('Cookie Clicker', 'candy'),
    'detective': ('Detective', 'treasure'), 'carol': ('Christmas Carol', 'bell'),
    'icefishing': ('Ice Fishing', 'frost'), 'snowman': ('Build a Snowman', 'snow'),
    'reaction': ('Reaction', 'bell'), 'sleighescape': ('Sleigh Escape', 'sleigh'),
    'emojipuzzle': ('Emoji Puzzle', 'elf'), 'catchgrinch': ('Catch the Grinch', 'tree'),
}


GAME_ART = {
    'number': ('cane', 'hashtag', 'snow'),
    'imposter': ('frost', 'elf', 'bell'),
    'makeword': ('hashtag', 'quest', 'cane'),
    'findgift': ('tree', 'gift', 'snow'),
    'savesanta': ('sleigh', 'santa', 'reindeer'),
    'reindeerrace': ('sleigh', 'reindeer', 'bell'),
    'snowfight': ('frost', 'snow', 'cane'),
    'quiz': ('star', 'quest', 'bell'),
    'memory': ('hashtag', 'frost', 'star'),
    'cookieclicker': ('workshop', 'candy', 'gift'),
    'detective': ('quest', 'treasure', 'northpole'),
    'carol': ('tree', 'bell', 'star'),
    'icefishing': ('snow', 'frost', 'northpole'),
    'snowman': ('tree', 'snow', 'bell'),
    'reaction': ('snow', 'bell', 'frost'),
    'sleighescape': ('northpole', 'sleigh', 'frost'),
    'emojipuzzle': ('candy', 'elf', 'star'),
    'catchgrinch': ('gift', 'tree', 'northpole'),
}


def game_illustration(names):
    stage = Image.new('RGBA', (720, 245))
    draw = ImageDraw.Draw(stage)
    draw.rounded_rectangle((1, 1, 718, 243), radius=20, fill='#3c2330', outline='#794752', width=2)
    draw.ellipse((257, 21, 463, 226), fill='#512c3e', outline='#805062', width=1)
    draw.line((55, 187, 665, 187), fill='#744855', width=1)
    for x, y in ((82, 61), (229, 36), (490, 60), (629, 49), (643, 178)):
        draw.polygon(((x, y-5), (x+3, y), (x, y+5), (x-3, y)), fill='#bb8290')
    for index, (name, x, y, size) in enumerate(zip(names, (180, 360, 540), (127, 123, 127), (79, 156, 79))):
        art = card_icon(name)
        box = art.getchannel('A').point(lambda alpha: 255 if alpha > 70 else 0).getbbox()
        art = art.crop(box) if box else art
        art = art.copy()
        factor = min(size / art.width, size / art.height)
        art = art.resize((round(art.width * factor), round(art.height * factor)), Image.Resampling.LANCZOS)
        if index != 1:
            art.putalpha(art.getchannel('A').point(lambda alpha: round(alpha * 0.76)))
        stage.alpha_composite(art, (x - art.width // 2, y - art.height // 2))
    return stage


def wrap_question(text, max_width=780):
    lines = []
    line = ''
    measure = ImageDraw.Draw(Image.new('RGB', (1, 1)))
    for word in text.split():
        trial = f'{line} {word}'.strip()
        if line and measure.textlength(trial, font=font(30, True)) > max_width:
            lines.append(line)
            line = word
        else:
            line = trial
    if line:
        lines.append(line)
    return lines


def render_game_card(title, question, badge, detail, icon, artwork=None, *, illustration=None):
    lines = wrap_question(question)
    art_height = 260 if artwork or illustration else 0
    question_top = 143 + art_height
    footer_y = question_top + max(1, len(lines)) * 39 + 15
    image = Image.new('RGBA', (900, footer_y + 65))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((1, 1, 898, image.height - 2), radius=25, fill='#261720', outline='#683a48', width=2)
    draw.rounded_rectangle((25, 22, 874, 119), radius=16, fill='#3c202e')
    draw.text((47, 35), badge.upper(), font=font(14, True), fill='#f4bf83')
    fit_text(draw, (45, 59), title, 36, 710, '#fff3ee', bold=True)
    if artwork:
        with Image.open(artwork) as source:
            graphic = source.convert('RGBA')
        graphic.thumbnail((835, 246), Image.Resampling.LANCZOS)
        image.alpha_composite(graphic, ((900 - graphic.width) // 2, 130))
    elif illustration:
        graphic = game_illustration(illustration)
        image.alpha_composite(graphic, ((900 - graphic.width) // 2, 130))
    else:
        art = card_icon(icon).copy()
        art.thumbnail((69, 69), Image.Resampling.LANCZOS)
        image.alpha_composite(art, (819 - art.width // 2, 70 - art.height // 2))
    for index, line in enumerate(lines):
        fit_text(draw, (43, question_top + index * 39), line, 30, 815, '#fff3ee', bold=True)

    draw.line((43, footer_y, 855, footer_y), fill='#6d4652')
    fit_text(draw, (44, footer_y + 18), detail, 18, 803, '#f4bf83', bold=True)
    return image


async def send_game_card(ctx, title, question, badge, detail, icon, *, artwork=None, illustration=None, instructions='', fallback=True):
    output = BytesIO()
    render_game_card(title, question, badge, detail, icon, artwork, illustration=illustration).save(output, format='PNG')
    output.seek(0)
    file = discord.File(output, filename='game-card.png')
    view = discord.ui.LayoutView(timeout=None)
    parts = [discord.ui.MediaGallery(discord.MediaGalleryItem(
        'attachment://game-card.png', description=f'{title}. {question} {detail}'[:1000],
    ))]
    if instructions:
        parts.extend((divider(), discord.ui.TextDisplay(instructions)))
    parts.append(discord.ui.TextDisplay('-# Dev by Alter Devs - Shivam'))
    view.add_item(discord.ui.Container(*parts, accent_colour=0x9E2539))
    try:
        return await ctx.send(view=view, file=file)
    except discord.Forbidden:
        if not fallback:
            raise
        body = f'{question}\n\n**{detail}**'
        if instructions:
            body += '\n' + instructions
        return await send(ctx, title, body, icon)
    finally:
        file.close()
