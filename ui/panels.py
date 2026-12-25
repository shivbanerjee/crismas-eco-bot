import discord
from core.config import ROOT, SUPPORT
from data.catalog import CATEGORIES, ICONS, LABELS
FALLBACK_EMOJIS = {
    'bell': '🔔', 'candy': '🍬', 'cane': '🍭', 'crown': '👑',
    'delivery': '📦', 'divider': '✦', 'elf': '🧝', 'frost': '❄️',
    'gift': '🎁', 'hashtag': '#️⃣', 'headset': '🎧', 'hoho': '🎅',
    'northpole': '🎄', 'premium': '⭐', 'quest': '📜', 'reindeer': '🦌',
    'santa': '🎅', 'sleigh': '🛷', 'snow': '☃️', 'star': '⭐',
    'support': '🎅', 'treasure': '💰', 'tree': '🎄', 'workshop': '🏠',
}

BANNER_PATH = ROOT / 'assets/banner.png'
BANNERS = ROOT / 'assets/banners'
MENTION_BANNER = BANNERS / 'christmas-bells.png'
BELL_PATH = ROOT / 'assets/emojis/bell.png'
MENTION_TITLE = 'Christmas Bells'
MENTION_BODY = 'Hear that? The workshop is open.\n**Ring in the fun with /help.**'
MENTION_TEXT = f'🔔 **{MENTION_TITLE}**\n{MENTION_BODY}'


def emoji(bot, name):
    return bot.emojis_custom.get(f'santa_{name}') or FALLBACK_EMOJIS.get(name, '❄️')


def divider():
    return discord.ui.Separator(visible=True, spacing=discord.SeparatorSpacing.small)


def banner_gallery(path, description):
    return discord.ui.MediaGallery(discord.MediaGalleryItem(
        f'attachment://{path.name}', description=description,
    ))


def support_row(icon=None):
    return discord.ui.ActionRow(
        discord.ui.Button(label='Support Server', url=SUPPORT, emoji=icon),
    )


def mention_view(*, banner=False, bell=False):
    view = discord.ui.LayoutView(timeout=None)
    parts = []
    if banner:
        parts.extend((banner_gallery(MENTION_BANNER, MENTION_TITLE), divider()))
    title = discord.ui.TextDisplay(f'## {"" if bell else "🔔 "}{MENTION_TITLE}')
    body = discord.ui.TextDisplay(MENTION_BODY)
    if bell:
        parts.append(discord.ui.Section(
            title, body,
            accessory=discord.ui.Thumbnail(f'attachment://{BELL_PATH.name}', description='Christmas bell'),
        ))
    else:
        parts.extend((title, body))
    parts.extend((divider(), support_row()))
    view.add_item(discord.ui.Container(*parts, accent_colour=0xD7AD54))
    return view


def panel(bot,title,body,icon='santa',support=False,*,banner=None):
 v=discord.ui.LayoutView(timeout=180)
 parts=[discord.ui.TextDisplay(f'# {emoji(bot,icon)} {title}'),divider(),discord.ui.TextDisplay(body)]
 if banner:parts[:0] = [banner_gallery(banner, title), divider()]
 parts.extend([divider(),discord.ui.TextDisplay('-# Christmas Special • Developed by Alter Devs - Shivam')])
 if support:parts.extend((divider(), support_row(emoji(bot,'support'))))
 v.add_item(discord.ui.Container(*parts,accent_colour=0x9E2539));return v
async def send(ctx, title, body, icon='santa', support=False, banner=False):
    path = BANNER_PATH if banner is True else banner or None
    view = panel(ctx.bot, title, body, icon, support, banner=path)
    if path:
        return await ctx.send(view=view, file=discord.File(path, filename=path.name))
    return await ctx.send(view=view)


def help_banner(category):
    return BANNERS / f'{category.lower() if category else "workshop"}.png'

class HelpSelect(discord.ui.Select):
 def __init__(self,bot,owner,selected=None):
  self.owner=owner; self.bot=bot
  options=[discord.SelectOption(label='Workshop Home',value='home',default=selected is None,emoji=emoji(bot,'santa'))]
  options.extend(discord.SelectOption(label=LABELS[k],value=k,default=selected==k,emoji=emoji(bot,ICONS[k])) for k in CATEGORIES)
  super().__init__(placeholder='Explore the workshop',options=options)
 async def callback(self,i):
  if i.user.id!=self.owner:return await i.response.send_message('Ho Ho Ho! Open your own handbook with /help.',ephemeral=True)
  category = None if self.values[0] == 'home' else self.values[0]
  banner = help_banner(category)
  await i.response.edit_message(
      view=help_view(self.bot, self.owner, category),
      attachments=[discord.File(banner, filename=banner.name)],
  )
def help_view(bot,owner,category=None):
 title=LABELS[category] if category else "ALTER's Workshop"
 if category:
  body='Explore these festive commands:\n\n'+' · '.join('`/'+n+'`' for n in CATEGORIES[category].split())
  if category == 'Games':
   body += '\n\nPlay solo, or set `mode:party` to open a round to everyone in the channel.'
  if category == 'Information':
   body += '\n\nServer staff: `!teams` · `!adminpanel` · `!admincmd`'
   body += '\nPersonal prefix settings: `!noprefix` · `!np`'
 else:
  body='Ho Ho Ho! Welcome to my Christmas handbook.\n'+'Choose your next adventure.\n\n'+'\n'.join(f'{emoji(bot,ICONS[k])} **{LABELS[k]}**' for k in CATEGORIES)
 v=panel(bot,title,body,ICONS[category] if category else 'santa',banner=help_banner(category))
 c=v.children[0];c.add_item(divider());c.add_item(discord.ui.ActionRow(HelpSelect(bot,owner,category)))
 c.add_item(support_row(emoji(bot,'support')))
 return v
async def help_menu(ctx):
 banner = help_banner(None)
 await ctx.send(view=help_view(ctx.bot,ctx.author.id),file=discord.File(banner, filename=banner.name))
