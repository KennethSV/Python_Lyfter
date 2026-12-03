-- PostgreSQL
-- Tarea 1.4: Tabla cruz que relaciona los alquileres de los automoviles con los usuarios
-- La fecha_alquiler se genera automaticamente al ingresar una nueva fila

CREATE TABLE lyfter_car_rental.rentals (
    rental_id   SERIAL PRIMARY KEY,
    user_id     INT       NOT NULL REFERENCES lyfter_car_rental.users (user_id),
    car_id      INT       NOT NULL REFERENCES lyfter_car_rental.cars (car_id),
    rental_date TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    return_date TIMESTAMP,
    status      VARCHAR(20) NOT NULL DEFAULT 'Active'
                CHECK (status IN ('Active', 'Completed', 'Cancelled'))
);

INSERT INTO lyfter_car_rental.rentals (user_id, car_id, rental_date, return_date, status)
VALUES
(1, 1, '2026-01-01 09:00:00', '2026-01-01 09:00:00'::TIMESTAMP + INTERVAL '3 days', 'Completed'),
(2, 2, '2026-02-04 09:00:00', '2026-02-04 09:00:00'::TIMESTAMP + INTERVAL '3 days', 'Completed'),
(4, 3, '2026-03-07 09:00:00', '2026-03-07 09:00:00'::TIMESTAMP + INTERVAL '3 days', 'Completed'),
(5, 4, '2026-04-10 09:00:00', '2026-04-10 09:00:00'::TIMESTAMP + INTERVAL '3 days', 'Completed'),
(6, 5, '2026-05-13 09:00:00', '2026-05-13 09:00:00'::TIMESTAMP + INTERVAL '3 days', 'Completed'),
(7, 8, '2026-06-16 09:00:00', '2026-06-16 09:00:00'::TIMESTAMP + INTERVAL '3 days', 'Completed'),
(8, 9, '2026-07-19 09:00:00', '2026-07-19 09:00:00'::TIMESTAMP + INTERVAL '3 days', 'Completed'),
(9, 10, '2026-08-22 09:00:00', '2026-08-22 09:00:00'::TIMESTAMP + INTERVAL '3 days', 'Completed'),
(10, 11, '2026-09-25 09:00:00', '2026-09-25 09:00:00'::TIMESTAMP + INTERVAL '3 days', 'Completed'),
(11, 12, '2026-01-01 09:00:00', '2026-01-01 09:00:00'::TIMESTAMP + INTERVAL '3 days', 'Completed'),
(20, 23, '2026-10-05 14:30:00', NULL, 'Cancelled');

INSERT INTO lyfter_car_rental.rentals (user_id, car_id)
VALUES
(12, 13),
(13, 14),
(14, 15),
(15, 16),
(16, 17),
(17, 18),
(18, 21),
(19, 22);

UPDATE lyfter_car_rental.cars
SET status = 'Rented'
WHERE car_id IN (
    SELECT car_id FROM lyfter_car_rental.rentals WHERE status = 'Active'
);