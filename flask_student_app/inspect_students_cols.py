import sqlite3, os
path = os.path.abspath('students.db')
print('DB path:', path)
print('Exists:', os.path.exists(path))
conn = sqlite3.connect(path)
cur = conn.cursor()
cur.execute("PRAGMA table_info(students)")
cols = [row[1] for row in cur.fetchall()]
print('cols=', cols)
conn.close()