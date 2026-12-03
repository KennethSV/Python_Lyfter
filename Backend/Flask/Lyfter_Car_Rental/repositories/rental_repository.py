from db import SCHEMA, fetch_all, format_rows, transaction
from repositories import car_repository, user_repository
from repositories.filters import build_where_clause

RENTAL_STATUSES = ["Active", "Completed", "Cancelled"]
RENTAL_COLUMNS = ["rental_id", "user_id", "car_id", "rental_date", "return_date", "status"]


def list_rentals(filters):
    where_clause, params = build_where_clause(filters, RENTAL_COLUMNS)
    return fetch_all(
        f"SELECT * FROM {SCHEMA}.rentals{where_clause} ORDER BY rental_id",
        params,
    )


def create_rental(user_id, car_id):
    with transaction() as cursor:
        user = user_repository.get_rental_eligibility(cursor, user_id)
        if user is None:
            raise LookupError("Usuario no encontrado")
        if user["status"] != "Active":
            raise ValueError("El usuario no está activo")
        if user["is_delinquent"]:
            raise ValueError("El usuario es moroso y no puede alquilar")

        car = car_repository.lock_car(cursor, car_id)
        if car is None:
            raise LookupError("Automóvil no encontrado")
        if car["status"] != "Available":
            raise ValueError("El automóvil no está disponible")

        cursor.execute(
            f"""
            INSERT INTO {SCHEMA}.rentals (user_id, car_id)
            VALUES (%s, %s)
            RETURNING *
            """,
            (user_id, car_id),
        )
        rental = cursor.fetchone()
        car_repository.set_status(cursor, car_id, "Rented")

        return format_rows([rental])[0]


def change_status(rental_id, new_status):
    with transaction() as cursor:
        cursor.execute(
            f"SELECT rental_id, car_id, status FROM {SCHEMA}.rentals WHERE rental_id = %s FOR UPDATE",
            (rental_id,),
        )
        rental = cursor.fetchone()
        if rental is None:
            raise LookupError("Alquiler no encontrado")
        if rental["status"] == new_status:
            raise ValueError(f"El alquiler ya está en estado {new_status}")

        if new_status in ("Completed", "Cancelled"):
            if rental["status"] != "Active":
                raise ValueError("Solo se puede completar o cancelar un alquiler activo")

            
            return_date_sql = "CURRENT_TIMESTAMP" if new_status == "Completed" else "NULL"
            cursor.execute(
                f"""
                UPDATE {SCHEMA}.rentals
                SET status = %s, return_date = {return_date_sql}
                WHERE rental_id = %s
                RETURNING *
                """,
                (new_status, rental_id),
            )
            updated = cursor.fetchone()
            car_repository.set_status(cursor, rental["car_id"], "Available")

        else: 
            car = car_repository.lock_car(cursor, rental["car_id"])
            if car["status"] != "Available":
                raise ValueError("El automóvil ya no está disponible para reactivar el alquiler")

            cursor.execute(
                f"""
                UPDATE {SCHEMA}.rentals
                SET status = 'Active', return_date = NULL
                WHERE rental_id = %s
                RETURNING *
                """,
                (rental_id,),
            )
            updated = cursor.fetchone()
            car_repository.set_status(cursor, rental["car_id"], "Rented")

        return format_rows([updated])[0]