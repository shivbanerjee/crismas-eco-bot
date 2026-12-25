from io import BytesIO

import discord
from PIL import Image, ImageDraw

from ui.live_stats import card_icon, fit_text, font
from ui.panels import divider, emoji, support_row


TEAM_FILENAME = 'hoho-team.png'
ROLES = (
    ('ALTER', 'Server Owner', 'santa'),
    ('ALTER’s Right Hand', 'Workshop Lead', 'crown'),
    ('Elf Helpers', 'Help & Support', 'elf'),
)


def render_team_card(server, role_groups, secondary_owner=None):
    visible_rows = max(3, *(len(names) for names in role_groups))
    extra_height = (visible_rows - 3) * 22
    image = Image.new('RGBA', (900, 354 + extra_height))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((1, 1, 898, image.height - 2), radius=25, fill='#25151d', outline='#613347', width=2)
    draw.rounded_rectangle((26, 22, 873, 72), radius=13, fill='#3c1b2a')
    fit_text(draw, (49, 35), server, 21, 790, '#eab3b9', bold=True)

    colors = ('#f5c781', '#eba6af', '#b9dfc5')
    for index, ((title, job, icon), names) in enumerate(zip(ROLES, role_groups)):
        left = 26 + index * 287
        right = left + 273
        top = 91
        accent = colors[index]
        draw.rounded_rectangle((left, top, right, 332 + extra_height), radius=16, fill='#34202a', outline='#683a48')
        draw.rounded_rectangle((left + 99, 106, left + 174, 180), radius=14, fill='#452634')
        art = card_icon(icon).copy()
        art.thumbnail((63, 63), Image.Resampling.LANCZOS)
        image.alpha_composite(art, (left + 136 - art.width // 2, 143 - art.height // 2))
        fit_text(draw, (left + 17, 191), title, 23, 240, '#fff4ef', bold=True)
        draw.text((left + 18, 224), job.upper(), font=font(12, True), fill=accent)
        draw.line((left + 16, 248, right - 16, 248), fill='#68424e')
        display = names or ['No members assigned']
        for row, name in enumerate(display):
            fit_text(draw, (left + 17, 258 + row * 22), name, 16, 239, '#ecd9dc')
        if index == 0 and secondary_owner:
            draw.text((left + 17, 284), 'SECONDARY OWNER', font=font(11, True), fill=accent)
            fit_text(draw, (left + 17, 301), secondary_owner, 16, 239, '#ecd9dc')
    return image


def team_card_payload(bot, server, role_groups, secondary_owner=None):
    image = BytesIO()
    render_team_card(server, role_groups, secondary_owner).save(image, format='PNG')
    image.seek(0)
    description = 'HOHO Team · ' + ' · '.join(
        f'{title}: {", ".join(names) if names else "No members assigned"}'
        for (title, _, _), names in zip(ROLES, role_groups)
    )
    if secondary_owner:
        description = f'HOHO Team · Secondary Owner: {secondary_owner} · ' + description.removeprefix('HOHO Team · ')
    view = discord.ui.LayoutView(timeout=None)
    view.add_item(discord.ui.Container(
        discord.ui.TextDisplay('# HOHO Team'),
        divider(),
        discord.ui.MediaGallery(discord.MediaGalleryItem(
            f'attachment://{TEAM_FILENAME}', description=description[:1000],
        )),
        support_row(emoji(bot, 'support')),
        divider(),
        discord.ui.TextDisplay('-# Dev by Alter Devs - Shivam'),
        accent_colour=0x9E2539,
    ))
    return view, discord.File(image, filename=TEAM_FILENAME)
