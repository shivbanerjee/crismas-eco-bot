from discord.ext import commands
from services.commands import dispatch

class ProfileCog(commands.Cog):
    @commands.hybrid_command(name="profile", description="ALTER Christmas profile command")
    async def profile(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "profile", arg)

    @commands.hybrid_command(name="rank", description="ALTER Christmas rank command")
    async def rank(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "rank", arg)

    @commands.hybrid_command(name="leaderboard", description="ALTER Christmas leaderboard command")
    async def leaderboard(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "leaderboard", arg)

    @commands.hybrid_command(name="stats", description="ALTER Christmas stats command")
    async def stats(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "stats", arg)

    @commands.hybrid_command(name="badges", description="ALTER Christmas badges command")
    async def badges(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "badges", arg)

    @commands.hybrid_command(name="level", description="ALTER Christmas level command")
    async def level(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "level", arg)

    @commands.hybrid_command(name="title", description="ALTER Christmas title command")
    async def title(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "title", arg)

    @commands.hybrid_command(name="collection", aliases=["colection"], description="ALTER Christmas collection command")
    async def collection(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "collection", arg)

    @commands.hybrid_command(name="gamestats", description="ALTER Christmas gamestats command")
    async def gamestats(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "gamestats", arg)

    @commands.hybrid_command(name="christmasrank", description="ALTER Christmas christmasrank command")
    async def christmasrank(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "christmasrank", arg)

async def setup(bot):
    await bot.add_cog(ProfileCog())
