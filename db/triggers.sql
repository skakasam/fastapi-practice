CREATE TRIGGER bookings_no_overlap_insert
BEFORE INSERT ON bookings
WHEN EXISTS (
    SELECT 1
    FROM bookings AS existing
    WHERE existing.room_id = NEW.room_id
      AND existing.checkout_dttm > NEW.checkin_dttm
      AND existing.checkin_dttm < NEW.checkout_dttm
)
BEGIN
    SELECT RAISE(ABORT, 'booking conflict');
END;

CREATE TRIGGER bookings_no_overlap_update
BEFORE UPDATE OF room_id, checkin_dttm, checkout_dttm
ON bookings
WHEN EXISTS (
    SELECT 1
    FROM bookings AS existing
    WHERE existing.room_id = NEW.room_id
      AND existing.id != OLD.id
      AND existing.checkout_dttm > NEW.checkin_dttm
      AND existing.checkin_dttm < NEW.checkout_dttm
)
BEGIN
    SELECT RAISE(ABORT, 'booking conflict');
END;