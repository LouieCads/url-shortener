from db import get_db


def create_url(original_url, short_code):
    db = get_db()
    db.execute(
        'INSERT INTO urls (original_url, short_code) VALUES (?, ?)',
        (original_url, short_code)
    )
    db.commit()
    return get_url_by_short_code(short_code)


def get_url_by_short_code(short_code):
    row = get_db().execute(
        'SELECT * FROM urls WHERE short_code = ?', (short_code,)
    ).fetchone()
    return dict(row) if row else None


def increment_click_count(short_code):
    db = get_db()
    db.execute(
        'UPDATE urls SET click_count = click_count + 1 WHERE short_code = ?',
        (short_code,)
    )
    db.commit()
