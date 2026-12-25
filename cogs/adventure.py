from discord.ext import commands
from services.commands import dispatch

class AdventureCog(commands.Cog):
    @commands.hybrid_command(name="adventure", description="ALTER Christmas adventure command")
    async def adventure(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "adventure", arg)

    @commands.hybrid_command(name="explore", description="ALTER Christmas explore command")
    async def explore(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "explore", arg)

    @commands.hybrid_command(name="northpole", description="ALTER Christmas northpole command")
    async def northpole(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "northpole", arg)

    @commands.hybrid_command(name="recover", description="ALTER Christmas recover command")
    async def recover(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "recover", arg)

    @commands.hybrid_command(name="deliver", description="ALTER Christmas deliver command")
    async def deliver(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "deliver", arg)

    @commands.hybrid_command(name="rescue", description="ALTER Christmas rescue command")
    async def rescue(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "rescue", arg)

    @commands.hybrid_command(name="treasure", description="ALTER Christmas treasure command")
    async def treasure(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "treasure", arg)

    @commands.hybrid_command(name="map", description="ALTER Christmas map command")
    async def map(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "map", arg)

    @commands.hybrid_command(name="mission", description="ALTER Christmas mission command")
    async def mission(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "mission", arg)

    @commands.hybrid_command(name="workshop", description="ALTER Christmas workshop command")
    async def workshop(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "workshop", arg)

    @commands.hybrid_command(name="repair", description="ALTER Christmas repair command")
    async def repair(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "repair", arg)

    @commands.hybrid_command(name="reindeer", description="ALTER Christmas reindeer command")
    async def reindeer(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "reindeer", arg)

    @commands.hybrid_command(name="sleigh", description="ALTER Christmas sleigh command")
    async def sleigh(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "sleigh", arg)

    @commands.hybrid_command(name="christmas", description="ALTER Christmas christmas command")
    async def christmas(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "christmas", arg)

    @commands.hybrid_command(name="progress", description="ALTER Christmas progress command")
    async def progress(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "progress", arg)

async def setup(bot):
    await bot.add_cog(AdventureCog())
