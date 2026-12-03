-- PostgreSQL
-- Tarea 2: Cambiar el estado de un automovil
-- No se modifica un auto que este alquilado, primero se debe completar el alquiler

UPDATE lyfter_car_rental.cars
SET status = 'Maintenance'
WHERE car_id = 1
  AND status <> 'Rented'
RETURNING car_id, brand, model, status;