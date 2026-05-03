import sqlite3
from flask import g, current_app


def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(
            current_app.config['DATABASE'],
            detect_types=sqlite3.PARSE_DECLTYPES
        )
        g.db.row_factory = sqlite3.Row
    return g.db


def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    db.execute('''
        CREATE TABLE IF NOT EXISTS urls (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            original_url TEXT NOT NULL,
            short_code   TEXT UNIQUE NOT NULL,
            created_at   DATETIME DEFAULT CURRENT_TIMESTAMP,
            click_count  INTEGER DEFAULT 0
        )
    ''')
    db.commit()


def init_app(app):
    app.teardown_appcontext(close_db)
