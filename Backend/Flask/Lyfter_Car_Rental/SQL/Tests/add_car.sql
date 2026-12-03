-- PostgreSQL
-- Tarea 2: Agregar un automovil nuevo

INSERT INTO lyfter_car_rental.cars (brand, model, manufacture_year)
VALUES ('Toyota', 'Corolla Cross', 2025)
RETURNING car_id, brand, model, manufacture_year, status;