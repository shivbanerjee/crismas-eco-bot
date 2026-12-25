from discord.ext import commands
from services.commands import dispatch

class QuestsCog(commands.Cog):
    @commands.hybrid_command(name="quests", description="ALTER Christmas quests command")
    async def quests(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "quests", arg)

    @commands.hybrid_command(name="dailyquest", description="ALTER Christmas dailyquest command")
    async def dailyquest(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "dailyquest", arg)

    @commands.hybrid_command(name="weeklyquest", description="ALTER Christmas weeklyquest command")
    async def weeklyquest(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "weeklyquest", arg)

    @commands.hybrid_command(name="claim", description="ALTER Christmas claim command")
    async def claim(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "claim", arg)

    @commands.hybrid_command(name="streak", description="ALTER Christmas streak command")
    async def streak(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "streak", arg)

    @commands.hybrid_command(name="achievements", description="ALTER Christmas achievements command")
    async def achievements(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "achievements", arg)

    @commands.hybrid_command(name="challenges", description="ALTER Christmas challenges command")
    async def challenges(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "challenges", arg)

    @commands.hybrid_command(name="calendar", description="ALTER Christmas calendar command")
    async def calendar(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "calendar", arg)

    @commands.hybrid_command(name="advent", description="ALTER Christmas advent command")
    async def advent(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "advent", arg)

    @commands.hybrid_command(name="rewards", description="ALTER Christmas rewards command")
    async def rewards(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "rewards", arg)

async def setup(bot):
    await bot.add_cog(QuestsCog())
