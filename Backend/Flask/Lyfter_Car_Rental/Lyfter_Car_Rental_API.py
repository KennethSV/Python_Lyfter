"""
Lyfter Car Rental API

Ejemplos de filtros:
    GET /users?username=sofia.jimenez
    GET /cars?model=corolla
    GET /rentals?status=active
"""

from datetime import date
from functools import wraps

from flask import Flask, jsonify, request
from flask.views import MethodView
from psycopg2 import OperationalError, errors

from repositories import car_repository, rental_repository, user_repository
from repositories.car_repository import CAR_STATUSES
from repositories.rental_repository import RENTAL_STATUSES
from repositories.user_repository import USER_STATUSES

app = Flask(__name__)

def is_empty_field(value):
    return value is None or (isinstance(value, str) and not value.strip())


def get_status(data, valid_statuses, default=None):
    status = data.get("status", default)
    if is_empty_field(status):
        raise ValueError("El campo 'status' es obligatorio")

    status = str(status).strip().capitalize()
    if status not in valid_statuses:
        raise ValueError(f"Estado no válido. Estados permitidos: {', '.join(valid_statuses)}")
    return status


def get_json_body():
    return request.get_json(silent=True) or {}


def handle_errors(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except LookupError as error:
            return jsonify({"error": str(error)}), 404
        except ValueError as error:
            return jsonify({"error": str(error)}), 400
        except errors.UniqueViolation:
            return jsonify({"error": "Ya existe un registro con ese valor único (correo o username)"}), 400
        except OperationalError:
            return jsonify({"error": "No se pudo conectar a la base de datos"}), 500
        except Exception as error:
            return jsonify({"error": f"Error inesperado: {error}"}), 500
    return wrapper

class Users(MethodView):
    decorators = [handle_errors]

    def get(self):
        return jsonify(user_repository.list_users(request.args.to_dict())), 200

    def post(self):
        data = get_json_body()

        required = ["name", "email", "username", "password", "birth_date"]
        missing = [field for field in required if is_empty_field(data.get(field))]
        if missing:
            raise ValueError(f"Campos obligatorios faltantes: {', '.join(missing)}")

        try:
            birth_date = date.fromisoformat(data["birth_date"])
        except (TypeError, ValueError):
            raise ValueError("birth_date debe tener el formato YYYY-MM-DD")

        status = get_status(data, USER_STATUSES, default="Active")

        user = user_repository.create_user(
            name=data["name"].strip(),
            email=data["email"].strip(),
            username=data["username"].strip(),
            password=data["password"],
            birth_date=birth_date,
            status=status,
        )
        return jsonify(user), 201


class UserStatus(MethodView):
    decorators = [handle_errors]

    def patch(self, user_id):
        status = get_status(get_json_body(), USER_STATUSES)
        user = user_repository.update_status(user_id, status)
        if user is None:
            raise LookupError("Usuario no encontrado")
        return jsonify(user), 200


class UserDelinquent(MethodView):
    decorators = [handle_errors]

    def patch(self, user_id):
        is_delinquent = get_json_body().get("is_delinquent", True)
        if not isinstance(is_delinquent, bool):
            raise ValueError("El campo 'is_delinquent' debe ser true o false")

        user = user_repository.update_delinquent(user_id, is_delinquent)
        if user is None:
            raise LookupError("Usuario no encontrado")
        return jsonify(user), 200

class Cars(MethodView):
    decorators = [handle_errors]

    def get(self):
        return jsonify(car_repository.list_cars(request.args.to_dict())), 200

    def post(self):
        data = get_json_body()

        required = ["brand", "model", "manufacture_year"]
        missing = [field for field in required if is_empty_field(data.get(field))]
        if missing:
            raise ValueError(f"Campos obligatorios faltantes: {', '.join(missing)}")

        try:
            manufacture_year = int(data["manufacture_year"])
        except (TypeError, ValueError):
            raise ValueError("manufacture_year debe ser un número entero")
        if not 1950 <= manufacture_year <= 2100:
            raise ValueError("manufacture_year debe estar entre 1950 y 2100")

        status = get_status(data, CAR_STATUSES, default="Available")
        if status == "Rented":
            raise ValueError("Para alquilar un automóvil use POST /rentals")

        car = car_repository.create_car(
            brand=data["brand"].strip(),
            model=data["model"].strip(),
            manufacture_year=manufacture_year,
            status=status,
        )
        return jsonify(car), 201


class CarStatus(MethodView):
    decorators = [handle_errors]

    def patch(self, car_id):
        status = get_status(get_json_body(), CAR_STATUSES)
        if status == "Rented":
            raise ValueError("Para alquilar un automóvil use POST /rentals")
        return jsonify(car_repository.update_status(car_id, status)), 200

class Rentals(MethodView):
    decorators = [handle_errors]

    def get(self):
        return jsonify(rental_repository.list_rentals(request.args.to_dict())), 200

    def post(self):
        data = get_json_body()
        user_id = data.get("user_id")
        car_id = data.get("car_id")

        for name, value in (("user_id", user_id), ("car_id", car_id)):
            if not isinstance(value, int) or isinstance(value, bool):
                raise ValueError(f"El campo '{name}' es obligatorio y debe ser un número entero")

        return jsonify(rental_repository.create_rental(user_id, car_id)), 201


class RentalStatus(MethodView):
    decorators = [handle_errors]

    def patch(self, rental_id):
        status = get_status(get_json_body(), RENTAL_STATUSES)
        return jsonify(rental_repository.change_status(rental_id, status)), 200


class RentalComplete(MethodView):
    decorators = [handle_errors]

    def patch(self, rental_id):
        return jsonify(rental_repository.change_status(rental_id, "Completed")), 200

app.add_url_rule("/users", view_func=Users.as_view("users"))
app.add_url_rule("/users/<int:user_id>/status", view_func=UserStatus.as_view("user_status"))
app.add_url_rule("/users/<int:user_id>/delinquent", view_func=UserDelinquent.as_view("user_delinquent"))

app.add_url_rule("/cars", view_func=Cars.as_view("cars"))
app.add_url_rule("/cars/<int:car_id>/status", view_func=CarStatus.as_view("car_status"))

app.add_url_rule("/rentals", view_func=Rentals.as_view("rentals"))
app.add_url_rule("/rentals/<int:rental_id>/status", view_func=RentalStatus.as_view("rental_status"))
app.add_url_rule("/rentals/<int:rental_id>/complete", view_func=RentalComplete.as_view("rental_complete"))


if __name__ == "__main__":
    app.run(host="localhost", port=8001, debug=True)