import sqlite3, os
path=os.path.abspath('students.db')
print('DB path:', path)
print('Exists:', os.path.exists(path))
conn=sqlite3.connect(path)
cur=conn.cursor()
cur.execute('SELECT name FROM sqlite_master WHERE type=\'table\'')
print('Tables:', cur.fetchall())
conn.close()
