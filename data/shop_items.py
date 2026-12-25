from dataclasses import dataclass, replace


@dataclass(frozen=True)
class Item:
    price: int
    effect: str
    percent: int
    status: str = "active"


FAMILIES = {
    'work': ('work reward', (
        'elf-apron', 'gingerbread-mallet', 'cocoa-mug', 'gift-wrap-kit', 'workshop-gloves',
        'ribbon-spindle', 'toy-blueprint', 'pine-toolbox', 'frost-anvil', 'candy-cane-lathe',
        'peppermint-press', 'golden-workbench', 'holly-hammer', 'master-elf-belt', 'santa-toolkit',
    )),
    'daily': ('daily reward', (
        'advent-token', 'winter-diary', 'snowflake-stamp', 'holly-charm', 'festive-calendar',
        'morning-bell', 'cinnamon-candle', 'evergreen-journal', 'gingerbread-clock', 'christmas-lantern',
        'midnight-wreath', 'solstice-dial', 'star-calendar', 'first-snow-keepsake', 'north-pole-clock',
    )),
    'games': ('game win reward', (
        'snowball-badge', 'jingle-dice', 'ice-pawn', 'frost-marble', 'puzzle-ribbon',
        'reindeer-whistle', 'candy-paddle', 'sleigh-controller', 'elf-arcade-pass', 'snow-racing-goggles',
        'north-pole-scorecard', 'winter-trophy', 'gingerbread-medal', 'champion-bell', 'aurora-controller',
    )),
    'adventure': ('adventure reward', (
        'wool-mittens', 'pine-compass', 'snow-boots', 'trail-map', 'ember-lantern',
        'frost-rope', 'canvas-satchel', 'sleigh-runners', 'whiteout-goggles', 'ice-axe',
        'wayfarer-cloak', 'star-compass', 'aurora-lantern', 'reindeer-harness', 'polar-expedition-kit',
    )),
    'quest': ('quest reward', (
        'sealed-letter', 'elf-checklist', 'quest-scroll', 'holly-quill', 'reindeer-logbook',
        'snowfield-journal', 'wax-seal', 'winter-contract', 'candy-quest-board', 'santa-ledger',
        'frost-signet', 'golden-dispatch', 'north-pole-postbag', 'star-map', 'workshop-charter',
    )),
    'xp': ('XP earned', (
        'snowflake-pin', 'study-candle', 'star-ornament', 'icicle-pendant', 'elf-handbook',
        'gingerbread-tome', 'winter-magnifier', 'fable-journal', 'pine-rune', 'frost-pocket-watch',
        'luminous-quill', 'aurora-talisman', 'northern-atlas', 'workshop-almanac', 'solstice-codex',
    )),
    'discount': ('discount on gear purchases', (
        'winter-coupon', 'market-token', 'brass-key', 'ribbon-wallet', 'peppermint-voucher',
        'snowflake-card', 'gift-market-pass', 'evergreen-coin', 'merchant-satchel', 'frost-market-key',
        'golden-coupon', 'sleigh-club-card', 'winter-trade-pass', 'aurora-wallet', 'north-pole-pass',
    )),
}

CATALOG = {
    'cookie': Item(20, 'work', 5),
    'scarf': Item(80, 'xp', 10),
    'reindeer': Item(250, 'adventure', 20),
    'gift': Item(100, 'quest', 10),
    'snowglobe': Item(150, 'daily', 12),
}
for family, (_, items) in FAMILIES.items():
    for index, name in enumerate(items):
        points = 5 + index if family == 'discount' else 6 + 2 * index
        CATALOG[name] = Item(45 + index * 35, family, points)


def shop_catalog(store):
    overrides = store.shop_prices()
    items = {name: replace(item, price=overrides[name]) if name in overrides else item
             for name, item in CATALOG.items()}
    items.update({
        row['item']: Item(row['price'], row['effect'], row['percent'], row['status'])
        for row in store.shop_items()
    })
    return items


def shop_item(store, name):
    row = store.shop_item(name)
    if row is not None:
        return Item(row['price'], row['effect'], row['percent'], row['status'])
    return CATALOG.get(name)


def effect_text(item):
    if item is None:
        return 'Legacy item'
    if item.status == 'retired':
        return 'Retired'
    prefix = '' if item.effect == 'discount' else '+'
    return f'{prefix}{item.percent}% {FAMILIES[item.effect][0]}'


def equipped_percent(store, user_id, effect, profile=None):
    if profile is None:
        profile = store.user(user_id)
    name = profile['equipped']
    if not name:
        return 0
    item = shop_item(store, name)
    if item is None or item.status == 'retired' or item.effect != effect or not store.items(user_id).get(name):
        return 0
    return item.percent


def boosted(store, user_id, effect, amount, profile=None):
    percent = equipped_percent(store, user_id, effect, profile)
    return amount + (amount * percent + 99) // 100
