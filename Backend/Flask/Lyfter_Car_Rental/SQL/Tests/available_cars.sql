-- PostgreSQL
-- Tarea 2: Obtener todos los automoviles disponibles

SELECT car_id, brand, model, manufacture_year, status
FROM lyfter_car_rental.cars
WHERE status = 'Available'
ORDER BY car_id;