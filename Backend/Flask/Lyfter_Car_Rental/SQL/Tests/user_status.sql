-- PostgreSQL
-- Tarea 2: Cambiar el estado de un usuario

UPDATE lyfter_car_rental.users
SET status = 'Inactive'
WHERE user_id = 1
RETURNING user_id, username, status;