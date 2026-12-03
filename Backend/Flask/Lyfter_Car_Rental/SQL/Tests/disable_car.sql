-- PostgreSQL
-- Tarea 2: Deshabilitar un automovil del alquiler
-- Solo se deshabilita si no tiene un alquiler activo

UPDATE lyfter_car_rental.cars
SET status = 'Disabled'
WHERE car_id = 3
  AND status <> 'Rented'
RETURNING car_id, brand, model, status;