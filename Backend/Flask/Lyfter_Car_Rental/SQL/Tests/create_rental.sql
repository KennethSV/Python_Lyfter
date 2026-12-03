-- PostgreSQL
-- Tarea 2: Generar un alquiler nuevo con los datos de un usuario y un automovil

DO $$
DECLARE
    v_user_id          INT := 2;
    v_car_id           INT := 2;
    v_user_status      VARCHAR;
    v_user_delinquent  BOOLEAN;
    v_car_status       VARCHAR;
    v_rental_id        INT;
BEGIN
    SELECT status, is_delinquent
      INTO v_user_status, v_user_delinquent
    FROM lyfter_car_rental.users
    WHERE user_id = v_user_id;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Transacción cancelada: el usuario con ID % no existe.', v_user_id;
    END IF;

    IF v_user_status <> 'Active' THEN
        RAISE EXCEPTION 'Transacción cancelada: el usuario con ID % no está activo.', v_user_id;
    END IF;

    IF v_user_delinquent THEN
        RAISE EXCEPTION 'Transacción cancelada: el usuario con ID % está marcado como moroso.', v_user_id;
    END IF;

    SELECT status
      INTO v_car_status
    FROM lyfter_car_rental.cars
    WHERE car_id = v_car_id
    FOR UPDATE;

    IF NOT FOUND THEN
        RAISE EXCEPTION 'Transacción cancelada: el automóvil con ID % no existe.', v_car_id;
    END IF;

    IF v_car_status <> 'Available' THEN
        RAISE EXCEPTION 'Transacción cancelada: el automóvil con ID % no está disponible (estado: %).',
            v_car_id, v_car_status;
    END IF;

    INSERT INTO lyfter_car_rental.rentals (user_id, car_id)
    VALUES (v_user_id, v_car_id)
    RETURNING rental_id INTO v_rental_id;

    UPDATE lyfter_car_rental.cars
    SET status = 'Rented'
    WHERE car_id = v_car_id;

    RAISE NOTICE 'Alquiler ID % creado: usuario % - automóvil %.',
        v_rental_id, v_user_id, v_car_id;
END;
$$;