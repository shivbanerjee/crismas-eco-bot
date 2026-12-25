from discord.ext import commands
from services.commands import dispatch

class GamesCog(commands.Cog):
    @commands.hybrid_command(name="flag", description="ALTER Christmas flag command")
    async def flag(self, ctx, *, mode: str = ""):
        await dispatch(ctx, "flag", mode)

    @commands.hybrid_command(name="logo", description="ALTER Christmas logo command")
    async def logo(self, ctx, *, mode: str = ""):
        await dispatch(ctx, "logo", mode)

    @commands.hybrid_command(name="number", description="ALTER Christmas number command")
    async def number(self, ctx, *, mode: str = ""):
        await dispatch(ctx, "number", mode)

    @commands.hybrid_command(name="imposter", description="ALTER Christmas imposter command")
    async def imposter(self, ctx, *, mode: str = ""):
        await dispatch(ctx, "imposter", mode)

    @commands.hybrid_command(name="makeword", description="ALTER Christmas makeword command")
    async def makeword(self, ctx, *, mode: str = ""):
        await dispatch(ctx, "makeword", mode)

    @commands.hybrid_command(name="findgift", description="ALTER Christmas findgift command")
    async def findgift(self, ctx, *, mode: str = ""):
        await dispatch(ctx, "findgift", mode)

    @commands.hybrid_command(name="savesanta", description="ALTER Christmas savesanta command")
    async def savesanta(self, ctx, *, mode: str = ""):
        await dispatch(ctx, "savesanta", mode)

    @commands.hybrid_command(name="reindeerrace", description="ALTER Christmas reindeerrace command")
    async def reindeerrace(self, ctx, *, mode: str = ""):
        await dispatch(ctx, "reindeerrace", mode)

    @commands.hybrid_command(name="snowfight", description="ALTER Christmas snowfight command")
    async def snowfight(self, ctx, *, mode: str = ""):
        await dispatch(ctx, "snowfight", mode)

    @commands.hybrid_command(name="quiz", description="ALTER Christmas quiz command")
    async def quiz(self, ctx, *, mode: str = ""):
        await dispatch(ctx, "quiz", mode)

    @commands.hybrid_command(name="memory", description="ALTER Christmas memory command")
    async def memory(self, ctx, *, mode: str = ""):
        await dispatch(ctx, "memory", mode)

    @commands.hybrid_command(name="cookieclicker", description="ALTER Christmas cookieclicker command")
    async def cookieclicker(self, ctx, *, mode: str = ""):
        await dispatch(ctx, "cookieclicker", mode)

    @commands.hybrid_command(name="detective", description="ALTER Christmas detective command")
    async def detective(self, ctx, *, mode: str = ""):
        await dispatch(ctx, "detective", mode)

    @commands.hybrid_command(name="carol", description="ALTER Christmas carol command")
    async def carol(self, ctx, *, mode: str = ""):
        await dispatch(ctx, "carol", mode)

    @commands.hybrid_command(name="icefishing", description="ALTER Christmas icefishing command")
    async def icefishing(self, ctx, *, mode: str = ""):
        await dispatch(ctx, "icefishing", mode)

    @commands.hybrid_command(name="snowman", description="ALTER Christmas snowman command")
    async def snowman(self, ctx, *, mode: str = ""):
        await dispatch(ctx, "snowman", mode)

    @commands.hybrid_command(name="reaction", description="ALTER Christmas reaction command")
    async def reaction(self, ctx, *, mode: str = ""):
        await dispatch(ctx, "reaction", mode)

    @commands.hybrid_command(name="sleighescape", description="ALTER Christmas sleighescape command")
    async def sleighescape(self, ctx, *, mode: str = ""):
        await dispatch(ctx, "sleighescape", mode)

    @commands.hybrid_command(name="emojipuzzle", description="ALTER Christmas emojipuzzle command")
    async def emojipuzzle(self, ctx, *, mode: str = ""):
        await dispatch(ctx, "emojipuzzle", mode)

    @commands.hybrid_command(name="catchgrinch", description="ALTER Christmas catchgrinch command")
    async def catchgrinch(self, ctx, *, mode: str = ""):
        await dispatch(ctx, "catchgrinch", mode)

async def setup(bot):
    await bot.add_cog(GamesCog())
