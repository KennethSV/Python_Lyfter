-- PostgreSQL
-- Tarea 2: Agregar un usuario nuevo

INSERT INTO lyfter_car_rental.users (name, email, username, password, birth_date)
VALUES ('Kenneth Solorzano Valverde', 'kenneth.solorzano@lyfter.com', 'kenneth.solorzano', crypt('Cisco123!', gen_salt('bf')), '1990-06-18')
RETURNING user_id, name, username, status;