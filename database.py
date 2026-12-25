


import sqlite3
from pathlib import Path
from datetime import date

DB_PATH = Path(__file__).parent / "library.db" # where is file 

def get_connection():
    connection = sqlite3.connect(DB_PATH) # connect to db 
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

def initialize_database(): # make tables 

    with get_connection() as connection:

        connection.execute("""
            CREATE TABLE IF NOT EXISTS shelves ( 
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE
            )
        """) # shelves with columns id, name 

        connection.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                author TEXT NOT NULL,
                title TEXT NOT NULL,
                type TEXT NOT NULL DEFAULT 'NA',
                shelf_id INTEGER,
                date_added TEXT NOT NULL,

                FOREIGN KEY (shelf_id)
                    REFERENCES shelves(id)
                    ON DELETE SET NULL
            )
        """) # books with author, title, type, shelf_id, date_added 


def get_shelves():

    with get_connection() as connection:
        return connection.execute("""
            SELECT * FROM shelves
            ORDER BY name
        """).fetchall() # get shelf content 


def add_shelf(name):

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO shelves (name)
            VALUES (?)
        """, (name.strip(),)) # add a shelf 


def delete_shelf(shelf_id):

    with get_connection() as connection:
        connection.execute("""
            DELETE FROM shelves
            WHERE id = ?
        """, (shelf_id,)) # delete a shelf 


def get_books():

    with get_connection() as connection:
        return connection.execute("""
            SELECT
                books.id,
                books.author,
                books.title,
                books.type,
                books.shelf_id,
                shelves.name AS shelf,
                books.date_added
            FROM books
            LEFT JOIN shelves
                ON books.shelf_id = shelves.id
            ORDER BY books.date_added DESC
        """).fetchall() # get all books 


def add_book(author, title, book_type="NA",
             shelf_id=None, date_added=None): # add a book 

    if date_added is None:
        date_added = date.today().isoformat()

    with get_connection() as connection:
        connection.execute("""
            INSERT INTO books
                (author, title, type, shelf_id, date_added)
            VALUES (?, ?, ?, ?, ?)
        """, (author, title, book_type, shelf_id, date_added))


def update_book(book_id, author, title, book_type,
                shelf_id, date_added): # update a book 

    with get_connection() as connection:
        connection.execute("""
            UPDATE books
            SET author = ?,
                title = ?,
                type = ?,
                shelf_id = ?,
                date_added = ?
            WHERE id = ?
        """, (author, title, book_type,
              shelf_id, date_added, book_id))


def delete_book(book_id): # delete a books 

    with get_connection() as connection:
        connection.execute("""
            DELETE FROM books
            WHERE id = ?
        """, (book_id,))


def get_book_count(): # how many books overall 

    with get_connection() as connection:
        result = connection.execute("""
            SELECT COUNT(*) FROM books
        """).fetchone()

        return result[0]


def get_shelf_book_count(shelf_id): # how many books in given shelf 

    with get_connection() as connection:
        result = connection.execute("""
            SELECT COUNT(*) FROM books
            WHERE shelf_id = ?
        """, (shelf_id,)).fetchone()

        return result[0]
