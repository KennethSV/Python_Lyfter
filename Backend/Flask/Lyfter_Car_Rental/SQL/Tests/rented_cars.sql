-- PostgreSQL
-- Tarea 2: Obtener todos los automoviles alquilados (con el usuario que lo tiene)

SELECT c.car_id, c.brand, c.model, c.manufacture_year,
       r.rental_id, r.rental_date,
       u.user_id, u.name, u.username
FROM lyfter_car_rental.cars c
JOIN lyfter_car_rental.rentals r ON r.car_id = c.car_id AND r.status = 'Active'
JOIN lyfter_car_rental.users u   ON u.user_id = r.user_id
WHERE c.status = 'Rented'
ORDER BY c.car_id;