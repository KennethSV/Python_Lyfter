-- PostgreSQL
-- Tarea 2: Confirmar la devolucion del auto al completar el alquiler
-- El auto vuelve a quedar 'Available' y el alquiler pasa a 'Completed'

DO $$
DECLARE
    v_rental_id     INT := 12;
    v_rental_status VARCHAR;
    v_car_id        INT;
BEGIN
    SELECT status, car_id
      INTO v_rental_status, v_car_id
    FROM lyfter_car_rental.rentals
    WHERE rental_id = v_rental_id
    FOR UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Transacción cancelada: el alquiler ID % no existe.', v_rental_id;
    END IF;

    IF v_rental_status <> 'Active' THEN
        RAISE EXCEPTION 'Transacción cancelada: el alquiler ID % no está activo (estado: %).',
            v_rental_id, v_rental_status;
    END IF;

    UPDATE lyfter_car_rental.rentals
    SET status = 'Completed',
        return_date = CURRENT_TIMESTAMP
    WHERE rental_id = v_rental_id;

    UPDATE lyfter_car_rental.cars
    SET status = 'Available'
    WHERE car_id = v_car_id;

    RAISE NOTICE 'Devolución procesada. Alquiler ID % completado, automóvil ID % disponible.',
        v_rental_id, v_car_id;
END;
$$;