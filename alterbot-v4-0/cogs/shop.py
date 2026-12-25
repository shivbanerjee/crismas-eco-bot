from discord.ext import commands
from services.commands import dispatch

class ShopCog(commands.Cog):
    @commands.hybrid_command(name="shop", description="ALTER Christmas shop command")
    async def shop(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "shop", arg)

    @commands.hybrid_command(name="buy", description="ALTER Christmas buy command")
    async def buy(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "buy", arg)

    @commands.hybrid_command(name="sell", description="ALTER Christmas sell command")
    async def sell(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "sell", arg)

    @commands.hybrid_command(name="inventory", description="ALTER Christmas inventory command")
    async def inventory(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "inventory", arg)

    @commands.hybrid_command(name="equip", description="ALTER Christmas equip command")
    async def equip(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "equip", arg)

    @commands.hybrid_command(name="unequip", description="ALTER Christmas unequip command")
    async def unequip(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "unequip", arg)

    @commands.hybrid_command(name="craft", description="ALTER Christmas craft command")
    async def craft(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "craft", arg)

    @commands.hybrid_command(name="upgrade", description="ALTER Christmas upgrade command")
    async def upgrade(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "upgrade", arg)

    @commands.hybrid_command(name="pets", description="ALTER Christmas pets command")
    async def pets(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "pets", arg)

    @commands.hybrid_command(name="open", description="ALTER Christmas open command")
    async def open(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "open", arg)

async def setup(bot):
    await bot.add_cog(ShopCog())
