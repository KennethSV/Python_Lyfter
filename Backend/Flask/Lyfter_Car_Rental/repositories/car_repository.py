from db import SCHEMA, fetch_all, fetch_one, format_rows, transaction
from repositories.filters import build_where_clause

CAR_STATUSES = ["Available", "Rented", "Maintenance", "Disabled"]
CAR_COLUMNS = ["car_id", "brand", "model", "manufacture_year", "status"]


def list_cars(filters):
    where_clause, params = build_where_clause(filters, CAR_COLUMNS)
    return fetch_all(
        f"SELECT * FROM {SCHEMA}.cars{where_clause} ORDER BY car_id",
        params,
    )


def create_car(brand, model, manufacture_year, status):
    return fetch_one(
        f"""
        INSERT INTO {SCHEMA}.cars (brand, model, manufacture_year, status)
        VALUES (%s, %s, %s, %s)
        RETURNING *
        """,
        (brand, model, manufacture_year, status),
    )

def lock_car(cursor, car_id):
    cursor.execute(
        f"SELECT car_id, status FROM {SCHEMA}.cars WHERE car_id = %s FOR UPDATE",
        (car_id,),
    )
    return cursor.fetchone()


def set_status(cursor, car_id, status):
    cursor.execute(
        f"UPDATE {SCHEMA}.cars SET status = %s WHERE car_id = %s RETURNING *",
        (status, car_id),
    )
    return cursor.fetchone()

def update_status(car_id, status):
    with transaction() as cursor:
        car = lock_car(cursor, car_id)
        if car is None:
            raise LookupError("Automóvil no encontrado")
        if car["status"] == "Rented":
            raise ValueError("El automóvil está alquilado, primero complete el alquiler")

        updated = set_status(cursor, car_id, status)
        return format_rows([updated])[0]