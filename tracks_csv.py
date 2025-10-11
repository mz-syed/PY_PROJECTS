import csv
import sqlite3
import os

connection = sqlite3.connect('tracks.sqlite')
cursor = connection.cursor()

cursor.executescript('''

DROP TABLE IF EXISTS Artist;
DROP TABLE IF EXISTS Genre;
DROP TABLE IF EXISTS Album;
DROP TABLE IF EXISTS Tracks;


CREATE TABLE Artist (
    id INTEGER PRIMARY KEY AUTOINCREMENT UNIQUE,
    name TEXT UNIQUE
);
                     
CREATE TABLE Genre (
    id INTEGER PRIMARY KEY AUTOINCREMENT UNIQUE,
    name TEXT UNIQUE
);

CREATE TABLE Album (
    id INTEGER PRIMARY KEY AUTOINCREMENT UNIQUE,
    artist_id INTEGER,
    title TEXT UNIQUE
);

CREATE TABLE Track (
    id INTEGER PRIMARY KEY AUTOINCREMENT UNIQUE,
    title TEXT UNIQUE,
    album_id INTEGER,
    genre_id INTEGER,
    len INTEGER, rating INTEGER, count INTEGER
)                   
''')

file_csv = input('Enter the CSV file path: ')
if len(file_csv.strip()) == 0:
    # sensible default if user just presses Enter
    file_csv = 'C:\\Users\\muaaz\\Downloads\\tracks\\tracks\\tracks.csv'
elif not os.path.exists(file_csv):
    raise SystemExit(f"CSV file not found: {file_csv}")

with open(file_csv, newline='', encoding='utf-8') as csvfile:
    reader = csv.reader(csvfile)
    for row in reader:
        # skip empty rows
        if not row:
            continue
        # strip whitespace from each field
        pieces = [p.strip() for p in row]
        if len(pieces) < 7:
            continue
        name, artist, album, count, rating, length, genre = pieces[:7]

        cursor.execute('INSERT OR IGNORE INTO Artist (name) VALUES ( ? )', (artist,))
        cursor.execute('SELECT id FROM Artist WHERE name = ?', (artist,))
        artist_id = cursor.fetchone()[0]

        cursor.execute('INSERT OR IGNORE INTO Genre (name) VALUES ( ? )', (genre,))
        cursor.execute('SELECT id FROM Genre WHERE name = ?', (genre,))
        genre_id = cursor.fetchone()[0]

        cursor.execute('INSERT OR IGNORE INTO Album (title, artist_id) VALUES ( ?, ? )', (album, artist_id))
        cursor.execute('SELECT id FROM Album WHERE title = ?', (album,))
        album_id = cursor.fetchone()[0]

        cursor.execute('INSERT OR REPLACE INTO Track (title, album_id, len, rating, count, genre_id) VALUES ( ?, ?, ?, ?, ?, ? )',
                      (name, album_id, length, rating, count, genre_id))

connection.commit()

displaysql = 'SELECT Track.title, Artist.name, Album.title, Genre.name FROM Track JOIN Album JOIN Artist JOIN Genre ON Track.album_id = Album.id AND Album.artist_id = Artist.id AND Track.genre_id = Genre.id ORDER BY Artist.name LIMIT 3'
for row in cursor.execute(displaysql):
    print(str(f"{row[0]}, {row[1]}, {row[2]}, {row[3]}"))
