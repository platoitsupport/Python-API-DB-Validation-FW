CREATE EXTENSION IF NOT EXISTS btree_gist;

CREATE TABLE bookings (
    id integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    room_id integer NOT NULL CHECK (room_id > 0),
    first_name text NOT NULL CHECK (length(btrim(first_name)) > 0),
    last_name text NOT NULL CHECK (length(btrim(last_name)) > 0),
    deposit_paid boolean NOT NULL,
    check_in date NOT NULL,
    check_out date NOT NULL,
    CONSTRAINT bookings_valid_stay CHECK (check_out > check_in),
    CONSTRAINT bookings_room_dates_no_overlap
        EXCLUDE USING gist (
            room_id WITH =,
            daterange(check_in, check_out, '[)') WITH &&
        )
);
