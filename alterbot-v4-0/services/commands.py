import random, datetime
import discord
from data.catalog import CATEGORIES, ICONS
from data.shop_items import boosted, effect_text, equipped_percent, shop_catalog, shop_item
from ui.shop import show_listing
from ui.live_stats import TITLES, open_stats_card
from ui.memes import send_meme
from ui.panels import BANNERS, send, help_menu
from services.games import game
async def dispatch(ctx,n,arg):
 bot=ctx.bot; store=bot.store
 u=ctx.author.id;r=store.user(u); cat=next(k for k,v in CATEGORIES.items() if n in v.split()); icon=ICONS[cat]
 async def reply(s):
  banner = BANNERS / f'{n}.png' if n in ('shop', 'workshop') else False
  await send(ctx,n.title(),s,icon,banner=banner)
 if cat=='Games':return await game(ctx,n,arg)
 if n=='help':return await help_menu(ctx)
 if n=='invite':return await send(ctx,'Ho Ho Ho! Not so fast!',"You can't invite Santa Claus to your server, little elf! Santa is busy delivering presents.",banner=True)
 if n=='about':return await send(ctx,'About ALTER','Christmas games, quests and festive adventures\nDeveloped by Alter Devs - Shivam',support=True,banner=True)
 if n=='ping':return await reply(f'{round(bot.latency*1000)} ms')
 if n in ('countdown','calendar','advent','christmas'):
  today=datetime.date.today(); target=datetime.date(today.year,12,25);target=target if target>=today else target.replace(year=today.year+1);return await reply(f'{(target-today).days} days until Christmas!')
 if n in TITLES:return await open_stats_card(ctx,n,r)
 if n in ('deposit','withdraw'):
  try:a=int(arg);assert a>0
  except (ValueError,AssertionError):return await reply(f'Usage: `/{n} 50`')
  source='coins' if n=='deposit' else 'bank';dest='bank' if source=='coins' else 'coins'
  if r[source]<a:return await reply('Not enough Candy Canes.')
  store.add(u,**{source:-a,dest:a});return await reply(f'Transferred {a} Candy Canes.')
 if n in ('pay','trade','gift'):
  try:
   target,amount=arg.split();v=int(target.strip('<@!>'));a=int(amount);assert a>0 and v!=u and r['coins']>=a
   member=await bot.fetch_user(v);assert not member.bot
  except (ValueError,AssertionError,discord.HTTPException):return await reply(f'Usage: `/{n} @user 20` (positive amount, sufficient balance)')
  if store.user(u)['coins']<a:return await reply('Insufficient funds.')
  store.add(u,coins=-a);store.add(v,coins=a);return await reply(f'Sent {a} Candy Canes to {member.display_name}.')
 if n in ('daily','weekly','monthly','work','beg','hunt','collect','bonus','earn','dailyquest','weeklyquest','claim'):
  secs,amount={'daily':(86400,100),'weekly':(604800,500),'monthly':(2592000,1500),'dailyquest':(86400,80),'weeklyquest':(604800,350),'claim':(86400,50)}.get(n,(3600,25))
  if not store.cooldown(u,n,secs):return await reply('Already claimed. Come back later!')
  effect = 'quest' if n in ('dailyquest','weeklyquest','claim') else n
  amount = boosted(store,u,effect,amount,r)
  store.add(u,coins=amount,xp=boosted(store,u,'xp',5,r))
  return await reply(f'You earned **{amount} Candy Canes**!')
 if n in ('shop','buy','sell','craft','upgrade'):
  catalog = shop_catalog(store)
 if n=='shop':return await show_listing(ctx,arg,catalog={name:item for name,item in catalog.items() if item.status=='active'})
 if n in ('buy','sell','craft','upgrade'):
  item=arg.lower().strip()
  entry=catalog.get(item)
  if entry is None or entry.status=='retired' or (entry.status!='active' and n!='sell'):
   return await reply('This item is unavailable. Check `/shop` for current items.')
  price=entry.price
  if n=='sell':
   if not store.sell_item(u,item,price//2):return await reply('You do not own this item.')
   return await reply(f'Sold {item}.')
  cost=price if n=='buy' else price*2
  if n=='buy' and item!='gift':
   cost -= cost * equipped_percent(store,u,'discount',r) // 100
  if not store.purchase_item(u,item,cost):return await reply('Not enough Candy Canes.')
  return await reply(f'Added `{item}` for **{cost:,} Candy Canes**. Use `!equip {item}` to activate: {effect_text(entry)}.')
 if n in ('inventory','collection'):
  return await show_listing(ctx,arg,owned=store.items(u),equipped=r['equipped'])
 if n=='pets':
  return await reply(f"Reindeer × {store.items(u)['reindeer']}" if store.items(u).get('reindeer') else 'Nothing collected yet.')
 if n in ('equip','unequip','title'):
  value=arg.strip()[:40] if n!='unequip' else ''
  if n=='equip':value=value.lower()
  if n=='equip':
   entry = shop_item(store,value)
   if value not in store.items(u) or (entry is not None and entry.status=='retired'):
    return await reply('Choose an owned item that has not been retired.')
  if n=='title' and not value:return await reply(r['title'])
  with store.db:store.db.execute('UPDATE users SET '+('title' if n=='title' else 'equipped')+'=? WHERE id=?',(value,u))
  if n=='equip':return await reply(f'Equipped `{value}` · **{effect_text(entry)}**.')
  return await reply('Profile updated.')
 if n=='open':
  if not store.items(u).get('gift',0):return await reply('Buy a gift first.')
  store.item(u,'gift',-1);a=random.randint(20,180);store.add(u,coins=a);return await reply(f'Your gift contained {a} Candy Canes!')
 if n in ('leaderboard','christmasrank','rank'):
  field='gifts' if n=='christmasrank' else 'xp';rows=store.db.execute(f'SELECT id,{field} FROM users ORDER BY {field} DESC LIMIT 10').fetchall();return await reply('\n'.join(f'{i+1}. <@{x[0]}> — {x[1]}' for i,x in enumerate(rows)))
 if cat=='Profile' or n in ('progress','streak','achievements','rewards','quests','challenges'):
  return await reply(f'**{ctx.author.display_name}** · {r["title"]}\nLevel {1+r["xp"]//100} • XP {r["xp"]}\nWins {r["wins"]}/{r["games"]} • Gifts recovered {r["gifts"]}\nDaily quests: `/dailyquest` and `/weeklyquest`.')
 if cat=='Adventure':
  if n in ('map','northpole','mission','workshop','adventure'):return await reply('North Pole → Frozen Forest → Gift Cavern\nUse `/recover`, `/rescue` or `/deliver` to help ALTER.')
  if not store.cooldown(u,'adventure',120):return await reply('Your sleigh needs a two-minute rest.')
  a=random.randint(1,3)
  coins=boosted(store,u,'adventure',a*10,r)
  store.add(u,gifts=a,coins=coins,xp=boosted(store,u,'xp',10,r))
  return await reply(f'You recovered {a} lost gifts and earned {coins} Candy Canes!')
 if n in ('naughty','nice','santarate','elfrate'):return await reply(f'{arg or ctx.author.display_name}: **{random.randint(0,100)}%** {n}!')
 if n=='meme':return await send_meme(ctx,arg)
 if n=='joke':return await reply(random.choice(['What do snowmen eat for breakfast? Frosted flakes!','What is Santa’s favorite music? Wrap!']))
 if n=='fact':return await reply('Reindeer can see ultraviolet light.')
 if n=='secretsanta':
  names=arg.split();return await reply('Secret Santa pick: '+random.choice(names) if names else 'Usage: `/secretsanta name1 name2 name3`')
 return await reply(f'{ctx.author.display_name} sends Christmas {n} cheer to {arg or "everyone"}!')
