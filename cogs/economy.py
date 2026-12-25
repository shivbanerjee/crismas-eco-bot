from discord.ext import commands
from services.commands import dispatch

class EconomyCog(commands.Cog):
    @commands.hybrid_command(name="balance", aliases=["bal"], description="ALTER Christmas balance command")
    async def balance(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "balance", arg)

    @commands.hybrid_command(name="daily", description="ALTER Christmas daily command")
    async def daily(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "daily", arg)

    @commands.hybrid_command(name="weekly", description="ALTER Christmas weekly command")
    async def weekly(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "weekly", arg)

    @commands.hybrid_command(name="monthly", description="ALTER Christmas monthly command")
    async def monthly(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "monthly", arg)

    @commands.hybrid_command(name="work", description="ALTER Christmas work command")
    async def work(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "work", arg)

    @commands.hybrid_command(name="beg", description="ALTER Christmas beg command")
    async def beg(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "beg", arg)

    @commands.hybrid_command(name="hunt", description="ALTER Christmas hunt command")
    async def hunt(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "hunt", arg)

    @commands.hybrid_command(name="deposit", description="ALTER Christmas deposit command")
    async def deposit(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "deposit", arg)

    @commands.hybrid_command(name="withdraw", description="ALTER Christmas withdraw command")
    async def withdraw(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "withdraw", arg)

    @commands.hybrid_command(name="bank", description="ALTER Christmas bank command")
    async def bank(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "bank", arg)

    @commands.hybrid_command(name="pay", description="ALTER Christmas pay command")
    async def pay(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "pay", arg)

    @commands.hybrid_command(name="trade", description="ALTER Christmas trade command")
    async def trade(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "trade", arg)

    @commands.hybrid_command(name="collect", description="ALTER Christmas collect command")
    async def collect(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "collect", arg)

    @commands.hybrid_command(name="bonus", description="ALTER Christmas bonus command")
    async def bonus(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "bonus", arg)

    @commands.hybrid_command(name="earn", description="ALTER Christmas earn command")
    async def earn(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "earn", arg)

async def setup(bot):
    await bot.add_cog(EconomyCog())
