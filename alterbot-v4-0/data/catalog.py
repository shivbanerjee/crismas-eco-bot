from data.shop_items import CATALOG

CATEGORIES={
'Games':'flag logo number imposter makeword findgift savesanta reindeerrace snowfight quiz memory cookieclicker detective carol icefishing snowman reaction sleighescape emojipuzzle catchgrinch',
'Adventure':'adventure explore northpole recover deliver rescue treasure map mission workshop repair reindeer sleigh christmas progress',
'Economy':'balance daily weekly monthly work beg hunt deposit withdraw bank pay trade collect bonus earn',
'Fun':'hug kiss snowball gift wish naughty nice santarate elfrate joke fact meme cookie hotchocolate secretsanta',
'Quests':'quests dailyquest weeklyquest claim streak achievements challenges calendar advent rewards',
'Shop':'shop buy sell inventory equip unequip craft upgrade pets open',
'Profile':'profile rank leaderboard stats badges level title collection gamestats christmasrank',
'Information':'help invite ping about countdown'}
ICONS=dict(zip(CATEGORIES,['star','gift','cane','elf','quest','treasure','crown','bell']))
ITEMS = {name: item.price for name, item in CATALOG.items()}
LABELS=dict(zip(CATEGORIES,['Christmas Games','Gift Recovery','Christmas Economy','Fun & Social','Christmas Quests',"ALTER's Shop",'Profiles & Rankings','Information']))
QUESTIONS={
'makeword':[('T A S N A','santa'),('F T G I','gift'),('W O S N','snow')],
'quiz':[('What date is Christmas Day? (day number)','25'),('What is Rudolph’s nose color?','red')],
'carol':[('Dashing through the snow...','jingle bells'),('Silent night, holy ...','night')],
'emojipuzzle':[('⛄❄️','snowman'),('🦌🔴','rudolph')],
'detective':[('Elf A was asleep. Elf B had the stolen gift. Who stole it? (A/B)','b')],
'imposter':[('Which does not belong: elf, reindeer, pumpkin?','pumpkin')],
'snowman':[('What vegetable is used for a snowman nose?','carrot')]}
