import json
import sqlite3
import os

conn = sqlite3.connect('rosterdb.sqlite')
cur = conn.cursor()

# Do some setup
cur.executescript('''
DROP TABLE IF EXISTS User;
DROP TABLE IF EXISTS Member;
DROP TABLE IF EXISTS Course;

CREATE TABLE User (
    id     INTEGER PRIMARY KEY,
    name   TEXT UNIQUE
);

CREATE TABLE Course (
    id     INTEGER PRIMARY KEY,
    title  TEXT UNIQUE
);

CREATE TABLE Member (
    user_id     INTEGER,
    course_id   INTEGER,
    role        INTEGER,
    PRIMARY KEY (user_id, course_id)
)
''')

fname = input('Enter file name: ').strip()
if len(fname) == 0:
    fname = os.path.join(os.path.dirname(__file__), 'roster_data.json')

if not os.path.exists(fname):
    raise SystemExit(f"File not found: {fname}")

with open(fname, 'r', encoding='utf-8') as fh:
    str_data = fh.read()
json_data = json.loads(str_data)

for entry in json_data:

    name = entry[0]
    title = entry[1]
    role = entry[2]

    cur.execute('''INSERT OR IGNORE INTO User (name)
        VALUES ( ? )''', ( name, ) )
    cur.execute('SELECT id FROM User WHERE name = ? ', (name, ))
    user_id = cur.fetchone()[0]

    cur.execute('''INSERT OR IGNORE INTO Course (title)
        VALUES ( ? )''', ( title, ) )
    cur.execute('SELECT id FROM Course WHERE title = ? ', (title, ))
    course_id = cur.fetchone()[0]

    cur.execute('''INSERT OR REPLACE INTO Member
        (user_id, course_id, role) VALUES ( ?, ?, ? )''',
        ( user_id, course_id, role ) )

    conn.commit()

# displaysql = '''SELECT User.name,Course.title, Member.role FROM
               # User JOIN Member JOIN Course 
               # ON User.id = Member.user_id AND Member.course_id = Course.id
               # ORDER BY User.name DESC, Course.title DESC, Member.role DESC LIMIT 2;'''

displaysql = '''SELECT 'XYZZY' || hex(User.name || Course.title || Member.role ) AS X FROM 
                User JOIN Member JOIN Course 
                ON User.id = Member.user_id AND Member.course_id = Course.id
                ORDER BY X LIMIT 1;'''


for row in cur.execute(displaysql):
    print(str(f"{row[0]}"))
