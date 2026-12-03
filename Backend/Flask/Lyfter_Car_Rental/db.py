import os
from contextlib import contextmanager
from datetime import date, datetime

import psycopg2
from psycopg2.extras import RealDictCursor

DB_CONFIG = {
    "host": os.getenv("DB_HOST", "localhost"),
    "port": os.getenv("DB_PORT", "5432"),
    "dbname": os.getenv("DB_NAME", "postgres"),
    "user": os.getenv("DB_USER", "postgres"),
    "password": os.getenv("DB_PASSWORD", ""),
}

SCHEMA = "lyfter_car_rental"


def get_connection():
    return psycopg2.connect(**DB_CONFIG)


def format_rows(rows):
    formatted = []
    for row in rows:
        item = dict(row)
        for key, value in item.items():
            if isinstance(value, (date, datetime)):
                item[key] = value.isoformat()
        formatted.append(item)
    return formatted


@contextmanager
def transaction():
    connection = get_connection()
    try:
        with connection:
            with connection.cursor(cursor_factory=RealDictCursor) as cursor:
                yield cursor
    finally:
        connection.close()


def fetch_all(query, params=None):
    with transaction() as cursor:
        cursor.execute(query, params)
        return format_rows(cursor.fetchall())


def fetch_one(query, params=None):
    with transaction() as cursor:
        cursor.execute(query, params)
        row = cursor.fetchone()
        return format_rows([row])[0] if row else None