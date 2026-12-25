import re
from time import time

import discord

from ui.panels import divider, emoji, panel


DURATION = re.compile(r'([1-9][0-9]{0,4})([mhd])')
MINUTES = {'m': 1, 'h': 60, 'd': 1440}
MAX_DURATION = 30 * 24 * 60


def parse_duration(value):
    match = DURATION.fullmatch(value)
    if match is None:
        return None
    minutes = int(match[1]) * MINUTES[match[2]]
    return minutes if minutes <= MAX_DURATION else None


def set_no_prefix(store, guild_id, user_id, enabled, minutes=None):
    expires_at = int(time()) + 60 * minutes if minutes is not None else None
    store.set_no_prefix(guild_id, user_id, enabled, expires_at)


class PrefixOption(discord.ui.Button):
    def __init__(self, bot, guild_id, user_id, label, icon, enabled, minutes=None):
        super().__init__(label=label, emoji=emoji(bot, icon))
        self.bot = bot
        self.guild_id = guild_id
        self.user_id = user_id
        self.enabled = enabled
        self.minutes = minutes

    async def callback(self, interaction):
        if interaction.user.id != self.user_id:
            return await interaction.response.send_message('Open your own panel with `!np`.', ephemeral=True)
        set_no_prefix(self.bot.store, self.guild_id, self.user_id, self.enabled, self.minutes)
        await interaction.response.edit_message(view=prefix_view(self.bot, self.guild_id, self.user_id))


def prefix_view(bot, guild_id, user_id):
    enabled, expires = bot.store.no_prefix_state(guild_id, user_id)
    status = 'Off'
    if enabled:
        status = f'On · expires <t:{expires}:R>' if expires is not None else 'On · until you turn it off'
    view = panel(
        bot, 'ALTER No Prefix',
        f'**Status** · {status}\n'
        'Use `bal`, `team` or `shop` without `!` while this is on.\n'
        '-# Custom duration: `!np 2h` · maximum 30 days',
        'frost',
    )
    container = view.children[0]
    container.add_item(divider())
    presets = (
        ('15 min', 'frost', True, 15),
        ('1 hour', 'bell', True, 60),
        ('1 day', 'star', True, 1440),
        ('Until off', 'crown', True, None),
        ('Off', 'snow', False, None),
    )
    container.add_item(discord.ui.ActionRow(
        *(PrefixOption(bot, guild_id, user_id, *option) for option in presets),
    ))
    return view
