import asyncio
import re

import discord
from discord.ext import commands

from data.shop_items import FAMILIES, shop_catalog
from ui.panels import BANNERS, banner_gallery, divider, emoji, panel, send
from ui.team_card import team_card_payload


OWNER_LIMIT = 20
WORKSHOP_BANNER = BANNERS / 'workshop.png'
MEMBER_ID = re.compile(r'(?:<@!?(?P<mention>[0-9]{15,20})>|(?P<id>[0-9]{15,20}))')


MAX_ECONOMY_AMOUNT = 1_000_000_000
ECONOMY_DENIED = 'Only the owner of the ALTER application can change the shared economy.'


def positive_amount(value):
    value = value.strip()
    if not re.fullmatch(r'[0-9]{1,10}', value):
        return None
    amount = int(value)
    return amount if 1 <= amount <= MAX_ECONOMY_AMOUNT else None


ITEM_ID = re.compile(r'[a-z0-9]+(?:-[a-z0-9]+)*')
SHOP_STATUSES = {'hide': 'hidden', 'show': 'active', 'delete': 'retired'}


def edit_shop_item(store, action, name, price_text='', effect='', bonus_text=''):
    action, name, effect = action.strip().lower(), name.strip().lower(), effect.strip().lower()
    price_text, bonus_text = price_text.strip(), bonus_text.strip()
    if action not in ('add', 'edit', *SHOP_STATUSES):
        return 'Choose an action: `add`, `edit`, `hide`, `show`, or `delete`.'
    if len(name) > 40 or not ITEM_ID.fullmatch(name):
        return 'Use an item ID with letters, digits and hyphens, such as `mint-badge`.'
    item = shop_catalog(store).get(name)
    if action == 'add' and item is not None:
        return 'That item ID already exists. Use `edit`, or choose a new ID.'
    if action != 'add' and item is None:
        return 'Item not found. Use `!shop` to see the active item IDs.'
    if item is not None and item.status == 'retired':
        return 'That item is retired. Choose a new ID to add a replacement.'
    if action in SHOP_STATUSES:
        status = SHOP_STATUSES[action]
        store.save_shop_item(name, item.price, item.effect, item.percent, status)
        return {
            'hide': f'`{name}` is hidden from the shop. Owned copies still work.',
            'show': f'`{name}` is available in the shop again.',
            'delete': f'`{name}` was retired. Owned copies remain visible in collections.',
        }[action]

    price = positive_amount(price_text) if price_text else item.price if item else None
    if price is None:
        return 'Enter a whole price from 1 to 1,000,000,000 Candy Canes.'
    effect = effect or (item.effect if item else '')
    if effect not in FAMILIES:
        return 'Choose an effect: ' + ', '.join(f'`{key}`' for key in FAMILIES) + '.'
    percent = positive_amount(bonus_text) if bonus_text else item.percent if item else None
    limit = 25 if effect == 'discount' else 100
    if percent is None or percent > limit:
        return f'Enter a bonus from 1 to {limit}% for `{effect}`.'
    store.save_shop_item(name, price, effect, percent, item.status if item else 'active')
    return f'`{name}` · **{price:,} Candy Canes** · **{percent}% {FAMILIES[effect][0]}**.'


class ShopEditor(discord.ui.Modal):
    def __init__(self, bot):
        super().__init__(title='Shop editor')
        self.bot = bot
        self.action = discord.ui.TextInput(label='Action', placeholder='add / edit / hide / show / delete', max_length=6)
        self.item = discord.ui.TextInput(label='Item ID', placeholder='e.g. snowflake-pin', max_length=40)
        self.price = discord.ui.TextInput(label='Price in Candy Canes', required=False, max_length=10)
        self.effect = discord.ui.TextInput(
            label='Effect', placeholder='work / daily / games / adventure / quest / xp / discount',
            required=False, max_length=10,
        )
        self.bonus = discord.ui.TextInput(label='Bonus percent', required=False, max_length=3)
        for field in (self.action, self.item, self.price, self.effect, self.bonus):
            self.add_item(field)

    async def on_submit(self, interaction):
        if not await self.bot.is_owner(interaction.user):
            return await interaction.response.send_message(ECONOMY_DENIED)
        result = edit_shop_item(
            self.bot.store, self.action.value, self.item.value,
            self.price.value, self.effect.value, self.bonus.value,
        )
        await interaction.response.send_message(result, allowed_mentions=discord.AllowedMentions.none())


async def give_candy_canes(bot, guild, sender, target, value, destination):
    store = bot.store
    match = MEMBER_ID.fullmatch(target.strip())
    amount = positive_amount(value)
    destination = destination.strip().lower()
    if not match or amount is None or destination not in ('wallet', 'bank'):
        return 'Enter a member, a whole amount from 1 to 1,000,000,000, and a destination of wallet or bank.'
    user_id = int(match['mention'] or match['id'])
    if user_id > 2**63 - 1:
        return 'Use a valid Discord member ID.'
    try:
        member = await guild.fetch_member(user_id)
    except discord.NotFound:
        return 'Choose a current member of this server.'
    except discord.HTTPException:
        return 'Member verification failed. Try again.'
    if member.bot:
        return 'Choose a human member.'
    if not store.grant_candy_canes(user_id, amount, bank=destination == 'bank'):
        return "That player's balance is too high for this grant."
    balance = store.user(user_id)
    sender_name = discord.utils.escape_markdown(sender.display_name)
    body = (
        f'**{sender_name}** sent you **{amount:,} Candy Canes**.\n'
        f'Deposited into your **{destination}**.'
    )
    view = discord.ui.LayoutView(timeout=None)
    view.add_item(discord.ui.Container(
        discord.ui.TextDisplay(f'# {emoji(bot, "gift")} You received Candy Canes!'),
        divider(),
        discord.ui.TextDisplay(body),
        divider(),
        discord.ui.TextDisplay(
            f'### New balance\n'
            f'**Wallet** · {balance["coins"]:,} Candy Canes\n'
            f'**Bank** · {balance["bank"]:,} Candy Canes\n'
            f'**Total** · {balance["coins"] + balance["bank"]:,} Candy Canes'
        ),
        divider(),
        discord.ui.TextDisplay('-# Dev by Alter Devs - Shivam'),
        accent_colour=0xD7AD54,
    ))
    result = f'Added **{amount:,} Candy Canes** to <@{user_id}> · **{destination.title()}**.'
    try:
        await member.send(view=view, allowed_mentions=discord.AllowedMentions.none())
    except discord.HTTPException:
        return result + ' ALTER could not deliver the DM receipt.'
    return result + ' DM receipt sent.'


def staff_roles(guild):
    admins, moderators = [], []
    for role in reversed(guild.roles):
        if role.is_default():
            continue
        perms = role.permissions
        if perms.administrator or perms.manage_guild:
            admins.append(role)
        elif perms.moderate_members or perms.kick_members or perms.ban_members or perms.manage_messages:
            moderators.append(role)
    return admins, moderators


def can_open_panel(member, store):
    guild = member.guild
    return (
        member.id == guild.owner_id
        or member.guild_permissions.administrator
        or member.id in store.extra_owners(guild.id)
        or member.id == store.secondary_owner(guild.id)
    )


TEAM_LIMIT = 6
SUGGESTED_SECONDARY_OWNER = 1371003601635512320
TEAM_NAMES = {'right-hand': 'ALTER’s Right Hand', 'elf': 'Elf Helpers'}


def can_edit_team(member):
    return member.id == member.guild.owner_id or member.guild_permissions.administrator


def can_use_invite(member, store):
    return (
        can_edit_team(member) or member.id in store.santa_team(member.guild.id)
        or member.id == store.secondary_owner(member.guild.id)
    )


async def team_member(guild, user_id):
    member = guild.get_member(user_id)
    if member is not None:
        return member
    try:
        return await guild.fetch_member(user_id)
    except discord.HTTPException:
        return None


class TeamEditor(discord.ui.Modal):
    def __init__(self, bot, guild_id, *, secondary=False):
        super().__init__(title='Secondary Owner' if secondary else 'Manage ALTER’s team')
        self.bot = bot
        self.guild_id = guild_id
        suggestion = bot.store.secondary_owner(guild_id) or SUGGESTED_SECONDARY_OWNER
        self.member = discord.ui.TextInput(
            label='Member mention or Discord ID', max_length=24,
            default=str(suggestion) if secondary else None,
        )
        self.slot = discord.ui.TextInput(
            label='Assignment', placeholder='secondary / right-hand / elf / remove',
            max_length=10, default='secondary' if secondary else None,
        )
        self.add_item(self.member)
        self.add_item(self.slot)

    async def on_submit(self, interaction):
        await interaction.response.defer()
        result = await self.update_team(interaction.user.id)
        await interaction.followup.send(result, allowed_mentions=discord.AllowedMentions.none())

    async def update_team(self, editor_id):
        guild = self.bot.get_guild(self.guild_id)
        if guild is None:
            return 'ALTER is no longer in this server.'
        try:
            editor = await guild.fetch_member(editor_id)
        except discord.HTTPException:
            return 'ALTER could not verify your server access.'
        if not can_edit_team(editor):
            return 'Only the server owner or an administrator can edit this team.'
        match = MEMBER_ID.fullmatch(self.member.value.strip())
        slot = self.slot.value.strip().lower()
        if match is None or slot not in (*TEAM_NAMES, 'secondary', 'remove'):
            return 'Enter a member mention or ID, then choose `secondary`, `right-hand`, `elf`, or `remove`.'
        user_id = int(match['mention'] or match['id'])
        if user_id > 2**63 - 1:
            return 'Enter a valid Discord member ID.'
        secondary = self.bot.store.secondary_owner(guild.id)
        if (slot == 'secondary' or user_id == secondary) and editor_id != guild.owner_id:
            return 'Only the server owner can assign or change the Secondary Owner.'
        if slot == 'remove' and user_id == secondary:
            self.bot.store.remove_secondary_owner(guild.id, user_id)
            return 'Secondary Owner removed.'
        if slot == 'remove':
            changed = self.bot.store.remove_santa_team(guild.id, user_id)
            return 'Member removed from the team.' if changed else 'That member was not assigned.'
        if user_id == guild.owner_id:
            return 'The server owner already appears as ALTER.'
        member = await team_member(guild, user_id)
        if member is None or member.bot:
            return 'Choose a human member of this server.'
        if slot == 'secondary':
            self.bot.store.set_secondary_owner(guild.id, member.id)
            return f'<@{member.id}> now appears as **Secondary Owner** in `!team`.'
        if not self.bot.store.assign_santa_team(guild.id, member.id, slot, TEAM_LIMIT):
            return f'{TEAM_NAMES[slot]} already has {TEAM_LIMIT} members.'
        if member.id == secondary:
            self.bot.store.remove_secondary_owner(guild.id, member.id)
        return f'<@{member.id}> now appears under **{TEAM_NAMES[slot]}** in `!team`.'


class TeamButton(discord.ui.Button):
    def __init__(self, bot, guild_id, viewer_id, *, secondary=False):
        super().__init__(label='Secondary Owner' if secondary else 'Manage Team', emoji=emoji(bot, 'crown' if secondary else 'elf'))
        self.secondary = secondary
        self.bot = bot
        self.guild_id = guild_id
        self.viewer_id = viewer_id

    async def callback(self, interaction):
        if interaction.user.id != self.viewer_id:
            return await interaction.response.send_message('This panel belongs to another member.')
        await interaction.response.send_modal(TeamEditor(self.bot, self.guild_id, secondary=self.secondary))


class EconomyModal(discord.ui.Modal):
    def __init__(self, bot, guild):
        super().__init__(title='Give Candy Canes')
        self.bot = bot
        self.guild = guild
        self.target = discord.ui.TextInput(label='Discord member ID', max_length=24)
        self.amount = discord.ui.TextInput(label='Amount in Candy Canes', max_length=10)
        self.add_item(self.target)
        self.add_item(self.amount)
        self.destination = discord.ui.TextInput(label='Destination (wallet or bank)', default='bank', max_length=6)
        self.add_item(self.destination)

    async def on_submit(self, interaction):
        if not await self.bot.is_owner(interaction.user):
            return await interaction.response.send_message(ECONOMY_DENIED)
        await interaction.response.defer()
        guild = self.bot.get_guild(self.guild.id)
        result = await give_candy_canes(
            self.bot, guild, interaction.user, self.target.value, self.amount.value, self.destination.value,
        ) if guild else 'ALTER is no longer in this server.'
        await interaction.followup.send(result, allowed_mentions=discord.AllowedMentions.none())


class EconomyButton(discord.ui.Button):
    def __init__(self, bot, guild, viewer_id, action):
        super().__init__(
            label='Shop Editor' if action == 'price' else 'Give Candy Canes',
            emoji=emoji(bot, 'treasure' if action == 'price' else 'cane'),
            style=discord.ButtonStyle.primary,
        )
        self.bot = bot
        self.guild = guild
        self.viewer_id = viewer_id
        self.action = action

    async def callback(self, interaction):
        if interaction.user.id != self.viewer_id or not await self.bot.is_owner(interaction.user):
            return await interaction.response.send_message(ECONOMY_DENIED)
        modal = ShopEditor(self.bot) if self.action == 'price' else EconomyModal(self.bot, self.guild)
        await interaction.response.send_modal(modal)


class RefreshPanel(discord.ui.Button):
    def __init__(self, bot, guild, viewer_id, banner):
        super().__init__(label='Refresh', emoji=emoji(bot, 'frost'))
        self.bot = bot
        self.guild = guild
        self.viewer_id = viewer_id
        self.banner = banner

    async def callback(self, interaction):
        if interaction.user.id != self.viewer_id:
            return await interaction.response.send_message('This panel belongs to another member.', ephemeral=True)
        await interaction.response.defer()
        guild = self.bot.get_guild(self.guild.id)
        economy_access = await self.bot.is_owner(interaction.user)
        member = None
        if guild is not None:
            try:
                member = await guild.fetch_member(self.viewer_id)
            except discord.HTTPException:
                pass
        if member is None or not (economy_access or can_open_panel(member, self.bot.store)):
            return await interaction.edit_original_response(content=None, attachments=[], view=panel(
                self.bot, 'Panel unavailable', 'You no longer have access to this panel.', 'bell',
            ))
        new_view = admin_view(
            self.bot, guild, self.viewer_id, self.banner,
            economy_access=economy_access, team_access=can_edit_team(member),
            invite_access=can_use_invite(member, self.bot.store),
        )
        await interaction.edit_original_response(view=new_view)


def invite_row(bot):
    url = discord.utils.oauth_url(
        bot.user.id, scopes=('bot', 'applications.commands'),
    ) + '&integration_type=0'
    return discord.ui.ActionRow(discord.ui.Button(
        label='Invite Me', url=url, emoji=emoji(bot, 'santa'),
    ))



def admin_view(bot, guild, viewer_id, banner, *, economy_access=False, team_access=False, invite_access=False):
    extra_ids = bot.store.extra_owners(guild.id)
    extra = ', '.join(f'<@{user_id}>' for user_id in extra_ids) or 'None assigned'
    secondary = bot.store.secondary_owner(guild.id)
    deputy = f'<@{secondary}>' if secondary else 'None assigned'
    admins, moderators = staff_roles(guild)
    guild_name = discord.utils.escape_markdown(guild.name)
    view = discord.ui.LayoutView(timeout=180)
    parts = [
        banner_gallery(banner, 'ALTER’s Workshop'), divider(),
        discord.ui.TextDisplay(f'# {emoji(bot, "crown")} ALTER’s Admin Panel\n-# {guild_name}'),
        divider(),
        discord.ui.TextDisplay(
            f'### {emoji(bot, "elf")} Leadership\n'
            f'**Server Owner** · <@{guild.owner_id}>\n'
            f'**Secondary Owner** · {deputy}\n'
            f'**Extra Owners** · {extra}\n'
            f'-# {len(admins)} administration roles · {len(moderators)} moderation roles'
        ),
    ]
    if economy_access:
        catalog = shop_catalog(bot.store)
        active = sum(item.status == 'active' for item in catalog.values())
        hidden = sum(item.status == 'hidden' for item in catalog.values())
        parts.extend((divider(), discord.ui.TextDisplay(
            f'### {emoji(bot, "treasure")} Shop & Economy\n'
            f'**{active}** items on sale · **{hidden}** hidden\n'
            '-# Add, edit, hide, restore or retire shop items.'
        )))
    if viewer_id == guild.owner_id:
        parts.append(discord.ui.TextDisplay(
            '-# Manage access in the server · `!extraowner add @member` · `!extraowner remove @member`'
        ))
    buttons = [RefreshPanel(bot, guild, viewer_id, banner)]
    if team_access:
        buttons.append(TeamButton(bot, guild.id, viewer_id))
    if economy_access:
        buttons.extend(EconomyButton(bot, guild, viewer_id, action) for action in ('price', 'give'))
    parts.extend((divider(), discord.ui.ActionRow(*buttons)))
    if viewer_id == guild.owner_id:
        parts.append(discord.ui.ActionRow(TeamButton(bot, guild.id, viewer_id, secondary=True)))
    if invite_access and bot.user is not None:
        parts.append(invite_row(bot))
    parts.append(discord.ui.TextDisplay('-# Dev by Alter Devs - Shivam'))
    view.add_item(discord.ui.Container(*parts, accent_colour=0xD7AD54))
    return view


class StaffCog(commands.Cog):
    @commands.command(name='teams', aliases=['team'])
    async def teams(self, ctx):
        if ctx.guild is None:
            return await send(ctx, 'HOHO Team', 'Open this directory in a server.', 'elf')
        guild = ctx.guild
        assignments = ctx.bot.store.santa_team(guild.id)
        owner = guild.owner or await team_member(guild, guild.owner_id)
        members = await asyncio.gather(*(team_member(guild, user_id) for user_id in assignments))
        groups = (
            (owner.display_name if owner else f'User {guild.owner_id}',),
            *(tuple(member.display_name for member in members if member and not member.bot
                    and member.id != guild.owner_id and assignments[member.id] == slot)
              for slot in TEAM_NAMES),
        )
        secondary_id = ctx.bot.store.secondary_owner(guild.id)
        secondary = await team_member(guild, secondary_id) if secondary_id and secondary_id != guild.owner_id else None
        view, file = team_card_payload(ctx.bot, guild.name, groups, secondary.display_name if secondary and not secondary.bot else None)
        try:
            await ctx.send(view=view, file=file)
        finally:
            file.close()

    @commands.command(name='adminpanel')
    async def adminpanel(self, ctx):
        economy_access = ctx.guild is not None and await ctx.bot.is_owner(ctx.author)
        if ctx.guild is None or not (economy_access or can_open_panel(ctx.author, ctx.bot.store)):
            return await send(ctx, 'Panel unavailable', 'This panel is reserved for the server leadership.', 'bell')
        view = admin_view(
            ctx.bot, ctx.guild, ctx.author.id, WORKSHOP_BANNER,
            economy_access=economy_access, team_access=can_edit_team(ctx.author),
            invite_access=can_use_invite(ctx.author, ctx.bot.store),
        )
        file = discord.File(WORKSHOP_BANNER, filename=WORKSHOP_BANNER.name)
        try:
            await ctx.author.send(view=view, file=file)
        except discord.Forbidden:
            return await send(ctx, 'Your panel is private', 'Enable DMs from this server and try again.', 'bell')
        finally:
            file.close()
        await send(ctx, 'Panel sent', 'Check your direct messages.', 'crown')

    @commands.command(name='admminvinte', aliases=['admininvite', 'inv', 'adminv'])
    async def admininvite(self, ctx):
        if ctx.guild is None:
            return await send(ctx, 'Invite ALTER', 'Open this card in a server.', 'santa')
        if not can_use_invite(ctx.author, ctx.bot.store):
            return await send(ctx, 'Invite unavailable', 'Invite access is for administrators and HOHO Team members.', 'bell')
        if ctx.bot.user is None:
            return await send(ctx, 'Invite ALTER', 'ALTER is still starting up. Try again shortly.', 'santa')
        view = panel(ctx.bot, 'Invite ALTER', 'Choose **Invite Me** to add ALTER to a Discord server.', 'santa')
        container = view.children[0]
        container.add_item(divider())
        container.add_item(invite_row(ctx.bot))
        await ctx.send(view=view)

    @commands.command(name='admincmd')
    async def admincmd(self, ctx):
        if ctx.guild is None:
            return await send(ctx, 'ALTER Admin Commands', 'Open this list in a server.', 'crown')
        economy_access = await ctx.bot.is_owner(ctx.author)
        if not (economy_access or can_open_panel(ctx.author, ctx.bot.store)):
            return await send(ctx, 'Panel unavailable', 'This panel is reserved for the server leadership.', 'bell')
        lines = ['**`!adminpanel`** · Open your private ALTER admin panel.']
        if can_use_invite(ctx.author, ctx.bot.store):
            lines.append('**`!admminvinte`** · Open the invite card. Shortcuts: `!inv` or `!adminv`.')
        if can_edit_team(ctx.author):
            lines.append('**Manage Team** · Set ALTER’s Right Hand and Elf Helpers from the panel.')
        if ctx.author.id == ctx.guild.owner_id:
            lines.append('**`!extraowner add @member`** · Grant panel access.\n'
                         '**`!extraowner remove @member`** · Revoke panel access.')
        if economy_access:
            lines.append('**Shop Editor** · Add, edit, hide, restore or retire shop items.\n'
                         '**`!give @member 100 bank`** · Give Candy Canes. Use `wallet` for the wallet.')
        await send(ctx, 'ALTER Admin Commands', '\n\n'.join(lines), 'crown', banner=WORKSHOP_BANNER)

    @commands.command(name='give')
    async def give(self, ctx, target: str = '', amount: str = '', destination: str = 'wallet'):
        if not await ctx.bot.is_owner(ctx.author):
            return await send(ctx, 'Owner access only', ECONOMY_DENIED, 'bell')
        if ctx.guild is None or not target or not amount:
            return await send(ctx, 'Give Candy Canes', '`!give @member 100 wallet` · `!give @member 100 bank`', 'cane')
        if positive_amount(target) is not None and MEMBER_ID.fullmatch(amount):
            target, amount = amount, target
        result = await give_candy_canes(ctx.bot, ctx.guild, ctx.author, target, amount, destination)
        await send(ctx, 'Give Candy Canes', result, 'cane')

    @commands.command(name='extraowner')
    async def extraowner(self, ctx, action: str = '', target: str = ''):
        guild = ctx.guild
        if guild is None or ctx.author.id != guild.owner_id:
            return await send(ctx, 'Owner access only', 'Only the server owner can change Extra Owners.', 'bell')
        match = MEMBER_ID.fullmatch(target)
        if action.lower() not in ('add', 'remove') or match is None:
            return await send(ctx, 'Manage Extra Owners', '`!extraowner add @member` · `!extraowner remove @member`', 'crown')
        user_id = int(match['mention'] or match['id'])
        if user_id > 2**63 - 1:
            return await send(ctx, 'Member unavailable', 'Use a valid Discord member ID.', 'bell')
        if action.lower() == 'remove':
            changed = ctx.bot.store.remove_extra_owner(guild.id, user_id)
            return await send(ctx, 'Extra Owners', f'<@{user_id}> was removed.' if changed else 'That member had no extra access.', 'crown')
        try:
            member = await guild.fetch_member(user_id)
        except discord.NotFound:
            return await send(ctx, 'Member unavailable', 'Choose a current member of this server.', 'bell')
        if member.bot or user_id == guild.owner_id:
            return await send(ctx, 'Choose another member', 'Extra access is for other human members of this server.', 'bell')
        extra_ids = ctx.bot.store.extra_owners(guild.id)
        if user_id in extra_ids:
            return await send(ctx, 'Extra Owners', 'That member already has panel access.', 'crown')
        if len(extra_ids) >= OWNER_LIMIT:
            return await send(ctx, 'Extra Owners', f'This server already has {OWNER_LIMIT} Extra Owners.', 'crown')
        ctx.bot.store.add_extra_owner(guild.id, user_id)
        await send(ctx, 'Extra Owners', f'<@{user_id}> can now open the ALTER admin panel.', 'crown')


async def setup(bot):
    await bot.add_cog(StaffCog())
