import discord

from data.shop_items import effect_text, shop_item
from ui.panels import BANNERS, divider, emoji, panel, send


PAGE_SIZE = 8
SHOP_BANNER = BANNERS / 'shop.png'


class ListingButton(discord.ui.Button):
    def __init__(self, listing, page, step):
        super().__init__(label='Previous' if step < 0 else 'Next', emoji='◀️' if step < 0 else '▶️', disabled=not 1 <= page + step <= listing.pages)
        self.listing = listing
        self.page = page + step

    async def callback(self, interaction):
        listing = self.listing
        if interaction.user.id != listing.owner_id:
            return await interaction.response.send_message('Open your own copy to browse.', ephemeral=True)
        if 1 <= self.page <= listing.pages:
            await interaction.response.edit_message(view=listing.view(self.page))


class Listing:
    def __init__(self, ctx, title, rows, guidance, banner):
        self.bot = ctx.bot
        self.owner_id = ctx.author.id
        self.title = title
        self.rows = rows
        self.guidance = guidance
        self.banner = banner
        self.pages = max(1, (len(rows) + PAGE_SIZE - 1) // PAGE_SIZE)

    def view(self, page):
        start = (page - 1) * PAGE_SIZE
        empty = 'No items are currently on sale.' if self.banner else 'Nothing collected yet.'
        rows = '\n'.join(self.rows[start:start + PAGE_SIZE]) or empty
        footer = f'-# {self.guidance} · Page {page}/{self.pages}'
        view = panel(self.bot, self.title, f'{rows}\n\n{footer}', 'treasure', banner=self.banner)
        if self.pages > 1:
            container = view.children[0]
            container.add_item(divider())
            container.add_item(discord.ui.ActionRow(
                ListingButton(self, page, -1),
                ListingButton(self, page, 1),
            ))
        return view


async def show_listing(ctx, arg, *, catalog=None, owned=None, equipped=''):
    shop = catalog is not None
    if shop:
        rows = [f'`{name}` · **{item.price:,}** Candy Canes · {effect_text(item)}' for name, item in catalog.items()]
        title, guidance = 'ALTER’s Shop', f'{len(rows)} items · Buy with !buy <item>'
    else:
        rows = [
            f'`{name}` × {amount} · {effect_text(shop_item(ctx.bot.store, name))}' +
            (f' · {emoji(ctx.bot, "star")} **Equipped**' if name == equipped else '')
            for name, amount in sorted(owned.items())
        ]
        title, guidance = 'Collection', f'{len(rows)} owned items · Equip with !equip <item>'
    listing = Listing(ctx, title, rows, guidance, SHOP_BANNER if shop else None)
    arg = arg.strip()
    if arg and (not arg.isascii() or not arg.isdigit() or len(arg) > 3 or not 1 <= int(arg) <= listing.pages):
        return await send(ctx, title, f'Choose a page from 1 to {listing.pages}.', 'treasure')
    view = listing.view(int(arg) if arg else 1)
    if not shop:
        return await ctx.send(view=view)
    file = discord.File(SHOP_BANNER, filename=SHOP_BANNER.name)
    try:
        return await ctx.send(view=view, file=file)
    finally:
        file.close()
