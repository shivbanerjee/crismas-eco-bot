import sqlite3, time
class Store:
 def __init__(self,path):
  self.db=sqlite3.connect(path); self.db.row_factory=sqlite3.Row
  self.db.executescript('CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, coins INTEGER DEFAULT 100, bank INTEGER DEFAULT 0, wins INTEGER DEFAULT 0, games INTEGER DEFAULT 0, gifts INTEGER DEFAULT 0, xp INTEGER DEFAULT 0, equipped TEXT DEFAULT "", title TEXT DEFAULT "Little Elf"); CREATE TABLE IF NOT EXISTS cooldown(id INTEGER, action TEXT, stamp REAL, PRIMARY KEY(id,action)); CREATE TABLE IF NOT EXISTS items(id INTEGER,name TEXT,qty INTEGER,PRIMARY KEY(id,name));')
  self.db.execute(
   'CREATE TABLE IF NOT EXISTS extra_owners (guild_id INTEGER, user_id INTEGER, PRIMARY KEY (guild_id, user_id))'
  )

  self.db.execute(
   'CREATE TABLE IF NOT EXISTS shop_prices (item TEXT PRIMARY KEY, price INTEGER NOT NULL CHECK (price > 0))'
  )

  self.db.execute(
   'CREATE TABLE IF NOT EXISTS shop_catalog ('
   'item TEXT PRIMARY KEY, price INTEGER NOT NULL CHECK (price > 0), '
   'effect TEXT NOT NULL, percent INTEGER NOT NULL, '
   "status TEXT NOT NULL CHECK (status IN ('active', 'hidden', 'retired')))"
  )

  self.db.execute(
   'CREATE TABLE IF NOT EXISTS santa_team ('
   'guild_id INTEGER NOT NULL, user_id INTEGER NOT NULL, '
   "slot TEXT NOT NULL CHECK (slot IN ('right-hand', 'elf')), PRIMARY KEY (guild_id, user_id))"
  )

  self.db.execute(
   'CREATE TABLE IF NOT EXISTS no_prefix (guild_id INTEGER NOT NULL, user_id INTEGER NOT NULL, '
   'expires_at INTEGER, PRIMARY KEY (guild_id, user_id))'
  )

  self.db.execute(
   'CREATE TABLE IF NOT EXISTS santa_secondary_owner (guild_id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL)'
  )

 def secondary_owner(self, guild_id):
  row = self.db.execute('SELECT user_id FROM santa_secondary_owner WHERE guild_id=?', (guild_id,)).fetchone()
  return row['user_id'] if row is not None else None

 def set_secondary_owner(self, guild_id, user_id):
  with self.db:
   self.db.execute(
    'INSERT INTO santa_secondary_owner VALUES (?, ?) ON CONFLICT(guild_id) DO UPDATE SET user_id=excluded.user_id',
    (guild_id, user_id),
   )
   self.db.execute('DELETE FROM santa_team WHERE guild_id=? AND user_id=?', (guild_id, user_id))

 def remove_secondary_owner(self, guild_id, user_id):
  with self.db:
   self.db.execute('DELETE FROM santa_secondary_owner WHERE guild_id=? AND user_id=?', (guild_id, user_id))

 def santa_team(self, guild_id):
  rows = self.db.execute('SELECT user_id, slot FROM santa_team WHERE guild_id=? ORDER BY user_id', (guild_id,))
  return dict(rows)

 def assign_santa_team(self, guild_id, user_id, slot, limit):
  with self.db:
   result = self.db.execute(
    'INSERT INTO santa_team (guild_id, user_id, slot) '
    'SELECT ?, ?, ? WHERE '
    '(SELECT COUNT(*) FROM santa_team WHERE guild_id=? AND slot=? AND user_id<>?) < ? '
    'ON CONFLICT(guild_id,user_id) DO UPDATE SET slot=excluded.slot',
    (guild_id, user_id, slot, guild_id, slot, user_id, limit),
   )
  return result.rowcount == 1

 def remove_santa_team(self, guild_id, user_id):
  with self.db:
   result = self.db.execute('DELETE FROM santa_team WHERE guild_id=? AND user_id=?', (guild_id, user_id))
  return result.rowcount == 1

 def no_prefix_state(self, guild_id, user_id):
  row = self.db.execute('SELECT expires_at FROM no_prefix WHERE guild_id=? AND user_id=?',
                        (guild_id, user_id)).fetchone()
  if row is None:
   return False, None
  expiry = row['expires_at']
  if expiry is not None and expiry <= int(time.time()):
   return False, None
  return True, expiry

 def no_prefix_enabled(self, guild_id, user_id):
  return self.no_prefix_state(guild_id, user_id)[0]

 def set_no_prefix(self, guild_id, user_id, enabled, expires_at=None):
  with self.db:
   if enabled:
    self.db.execute(
     'INSERT INTO no_prefix VALUES (?, ?, ?) '
     'ON CONFLICT(guild_id,user_id) DO UPDATE SET expires_at=excluded.expires_at',
     (guild_id, user_id, expires_at),
    )
   else:
    self.db.execute('DELETE FROM no_prefix WHERE guild_id=? AND user_id=?', (guild_id, user_id))

 def shop_prices(self):
  return dict(self.db.execute('SELECT item, price FROM shop_prices'))

 def shop_item(self, item):
  return self.db.execute('SELECT price, effect, percent, status FROM shop_catalog WHERE item=?', (item,)).fetchone()

 def shop_items(self):
  return self.db.execute('SELECT item, price, effect, percent, status FROM shop_catalog ORDER BY item').fetchall()

 def save_shop_item(self, item, price, effect, percent, status):
  with self.db:
   self.db.execute(
    'INSERT INTO shop_catalog VALUES (?, ?, ?, ?, ?) ON CONFLICT(item) DO UPDATE SET '
    'price=excluded.price, effect=excluded.effect, percent=excluded.percent, status=excluded.status',
    (item, price, effect, percent, status),
   )
   if status == 'retired':
    self.db.execute('UPDATE users SET equipped="" WHERE equipped=?', (item,))

 def grant_candy_canes(self, user_id, amount, *, bank=False):
  self.user(user_id)
  column = 'bank' if bank else 'coins'
  with self.db:
   result = self.db.execute(
    f'UPDATE users SET {column} = {column} + ? WHERE id = ? AND {column} <= ?',
    (amount, user_id, (2**63 - 1) - amount),
   )
  return result.rowcount == 1

 def extra_owners(self, guild_id):
  rows = self.db.execute('SELECT user_id FROM extra_owners WHERE guild_id=? ORDER BY user_id', (guild_id,))
  return tuple(row['user_id'] for row in rows)

 def add_extra_owner(self, guild_id, user_id):
  with self.db:
   self.db.execute('INSERT OR IGNORE INTO extra_owners VALUES (?, ?)', (guild_id, user_id))

 def remove_extra_owner(self, guild_id, user_id):
  with self.db:
   result = self.db.execute('DELETE FROM extra_owners WHERE guild_id=? AND user_id=?', (guild_id, user_id))
  return result.rowcount > 0

 def user(self,u):
  self.db.execute('INSERT OR IGNORE INTO users(id) VALUES(?)',(u,)); self.db.commit(); return self.db.execute('SELECT * FROM users WHERE id=?',(u,)).fetchone()
 def add(self,u,**values):
  self.user(u)
  with self.db:
   for k,v in values.items():
    assert k in ('coins','bank','wins','games','gifts','xp'); self.db.execute(f'UPDATE users SET {k}={k}+? WHERE id=?',(v,u))
 def purchase_item(self, user_id, item, cost):
  with self.db:
   result = self.db.execute('UPDATE users SET coins=coins-? WHERE id=? AND coins>=?', (cost, user_id, cost))
   if result.rowcount != 1:
    return False
   self.db.execute(
    'INSERT INTO items VALUES (?, ?, 1) ON CONFLICT(id,name) DO UPDATE SET qty=qty+1',
    (user_id, item),
   )
  return True

 def sell_item(self, user_id, item, amount):
  with self.db:
   result = self.db.execute('UPDATE items SET qty=qty-1 WHERE id=? AND name=? AND qty>0', (user_id, item))
   if result.rowcount != 1:
    return False
   self.db.execute('UPDATE users SET coins=coins+? WHERE id=?', (amount, user_id))
   self.clear_missing_equipment(user_id, item)
  return True

 def clear_missing_equipment(self, user_id, item):
  self.db.execute(
   'UPDATE users SET equipped="" WHERE id=? AND equipped=? AND '
   'NOT EXISTS (SELECT 1 FROM items WHERE id=? AND name=? AND qty>0)',
   (user_id, item, user_id, item),
  )

 def cooldown(self,u,a,seconds):
  row=self.db.execute('SELECT stamp FROM cooldown WHERE id=? AND action=?',(u,a)).fetchone(); now=time.time()
  if row and now-row[0]<seconds:return False
  with self.db:self.db.execute('INSERT OR REPLACE INTO cooldown VALUES(?,?,?)',(u,a,now))
  return True
 def items(self,u):return dict(self.db.execute('SELECT name,qty FROM items WHERE id=? AND qty>0',(u,)))
 def item(self,u,n,q):
  with self.db:
   self.db.execute('INSERT INTO items VALUES(?,?,?) ON CONFLICT(id,name) DO UPDATE SET qty=qty+excluded.qty',(u,n,q))
   if q < 0:
    self.clear_missing_equipment(u, n)
