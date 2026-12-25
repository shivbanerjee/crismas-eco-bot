from discord.ext import commands
from services.commands import dispatch

class FunCog(commands.Cog):
    @commands.hybrid_command(name="hug", description="ALTER Christmas hug command")
    async def hug(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "hug", arg)

    @commands.hybrid_command(name="kiss", description="ALTER Christmas kiss command")
    async def kiss(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "kiss", arg)

    @commands.hybrid_command(name="snowball", description="ALTER Christmas snowball command")
    async def snowball(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "snowball", arg)

    @commands.hybrid_command(name="gift", description="ALTER Christmas gift command")
    async def gift(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "gift", arg)

    @commands.hybrid_command(name="wish", description="ALTER Christmas wish command")
    async def wish(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "wish", arg)

    @commands.hybrid_command(name="naughty", description="ALTER Christmas naughty command")
    async def naughty(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "naughty", arg)

    @commands.hybrid_command(name="nice", description="ALTER Christmas nice command")
    async def nice(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "nice", arg)

    @commands.hybrid_command(name="santarate", description="ALTER Christmas santarate command")
    async def santarate(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "santarate", arg)

    @commands.hybrid_command(name="elfrate", description="ALTER Christmas elfrate command")
    async def elfrate(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "elfrate", arg)

    @commands.hybrid_command(name="joke", description="ALTER Christmas joke command")
    async def joke(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "joke", arg)

    @commands.hybrid_command(name="fact", description="ALTER Christmas fact command")
    async def fact(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "fact", arg)

    @commands.hybrid_command(name="meme", description="ALTER Christmas meme command")
    async def meme(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "meme", arg)

    @commands.hybrid_command(name="cookie", description="ALTER Christmas cookie command")
    async def cookie(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "cookie", arg)

    @commands.hybrid_command(name="hotchocolate", description="ALTER Christmas hotchocolate command")
    async def hotchocolate(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "hotchocolate", arg)

    @commands.hybrid_command(name="secretsanta", description="ALTER Christmas secretsanta command")
    async def secretsanta(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "secretsanta", arg)

async def setup(bot):
    await bot.add_cog(FunCog())
