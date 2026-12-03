from db import SCHEMA, fetch_all, fetch_one
from repositories.filters import build_where_clause

USER_STATUSES = ["Active", "Inactive"]
USER_COLUMNS = ["user_id", "name", "email", "username", "birth_date", "status", "is_delinquent"]

PUBLIC_FIELDS = "user_id, name, email, username, birth_date, status, is_delinquent"

def list_users(filters):
    where_clause, params = build_where_clause(filters, USER_COLUMNS)
    return fetch_all(
        f"SELECT {PUBLIC_FIELDS} FROM {SCHEMA}.users{where_clause} ORDER BY user_id",
        params,
    )


def create_user(name, email, username, password, birth_date, status):
    return fetch_one(
        f"""
        INSERT INTO {SCHEMA}.users (name, email, username, password, birth_date, status)
        VALUES (%s, %s, %s, crypt(%s, gen_salt('bf')), %s, %s)
        RETURNING {PUBLIC_FIELDS}
        """,
        (name, email, username, password, birth_date, status),
    )


def update_status(user_id, status):
    return fetch_one(
        f"UPDATE {SCHEMA}.users SET status = %s WHERE user_id = %s RETURNING {PUBLIC_FIELDS}",
        (status, user_id),
    )


def update_delinquent(user_id, is_delinquent):
    return fetch_one(
        f"UPDATE {SCHEMA}.users SET is_delinquent = %s WHERE user_id = %s RETURNING {PUBLIC_FIELDS}",
        (is_delinquent, user_id),
    )


def get_rental_eligibility(cursor, user_id):
    cursor.execute(
        f"SELECT user_id, status, is_delinquent FROM {SCHEMA}.users WHERE user_id = %s",
        (user_id,),
    )
    return cursor.fetchone()