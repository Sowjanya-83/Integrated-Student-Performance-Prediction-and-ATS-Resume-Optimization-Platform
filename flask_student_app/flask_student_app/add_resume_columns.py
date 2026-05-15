import sqlite3, os
path=os.path.abspath('students.db')
print('DB path:', path)
conn=sqlite3.connect(path)
cur=conn.cursor()
cur.execute('PRAGMA table_info(students)')
cols=[row[1] for row in cur.fetchall()]
print('Existing cols:', cols)
for name, ddl in [('resume_target_role', 'TEXT'), ('resume_score', 'REAL'), ('resume_score_label', 'TEXT'), ('resume_role_recommendation', 'TEXT'), ('resume_role_skills', 'TEXT')]:
    if name not in cols:
        print('Adding', name)
        cur.execute(f'ALTER TABLE students ADD COLUMN {name} {ddl}')
    else:
        print('Already has', name)
conn.commit()
cur.execute('PRAGMA table_info(students)')
print('Final cols:', [row[1] for row in cur.fetchall()])
conn.close()
