from discord.ext import commands
from services.commands import dispatch
from ui.no_prefix import parse_duration, prefix_view, set_no_prefix
from ui.panels import send

class InformationCog(commands.Cog):
    @commands.command(name='noprefix', aliases=['np'])
    async def noprefix(self, ctx, mode: str = '', duration: str = ''):
        guild_id = ctx.guild.id if ctx.guild is not None else 0
        user_id = ctx.author.id
        store = ctx.bot.store
        mode, duration = mode.lower(), duration.lower()
        if not duration and mode in ('', 'status'):
            return await ctx.send(view=prefix_view(ctx.bot, guild_id, user_id))
        if mode == 'off' and not duration:
            set_no_prefix(store, guild_id, user_id, False)
        elif mode == 'on' and not duration:
            set_no_prefix(store, guild_id, user_id, True)
        else:
            value = duration if mode == 'on' else mode if not duration else ''
            minutes = parse_duration(value)
            if minutes is None:
                return await send(ctx, 'ALTER No Prefix', 'Use `!np` to choose a duration, or try `!np 2h`.', 'frost')
            set_no_prefix(store, guild_id, user_id, True, minutes)
        return await ctx.send(view=prefix_view(ctx.bot, guild_id, user_id))

    @commands.hybrid_command(name="help", description="ALTER Christmas help command")
    async def help(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "help", arg)

    @commands.hybrid_command(name="invite", description="ALTER Christmas invite command")
    async def invite(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "invite", arg)

    @commands.hybrid_command(name="ping", description="ALTER Christmas ping command")
    async def ping(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "ping", arg)

    @commands.hybrid_command(name="about", description="ALTER Christmas about command")
    async def about(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "about", arg)

    @commands.hybrid_command(name="countdown", description="ALTER Christmas countdown command")
    async def countdown(self, ctx, *, arg: str = ""):
        await dispatch(ctx, "countdown", arg)

async def setup(bot):
    await bot.add_cog(InformationCog())
