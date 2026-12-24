WITH sample_bookings (room_name, guest_name, checkin_dttm, checkout_dttm) AS (
    VALUES
        ('Sunny Downtown Apartment', 'John Doe', '2026-12-01 14:00:00.000000', '2026-12-05 11:00:00.000000'),
        ('Riverside City Apartment', 'Jane Smith', '2026-12-02 15:00:00.000000', '2026-12-12 10:00:00.000000'),
        ('Garden View Apartment', 'Alice Johnson', '2026-12-03 16:00:00.000000', '2026-12-07 12:00:00.000000'),
        ('Riverside City Apartment', 'Bob Brown', '2026-12-21 14:00:00.000000', '2026-12-25 11:00:00.000000'),
        ('Sunny Downtown Apartment', 'Charlie Davis', '2026-12-22 13:00:00.000000', '2026-12-31 11:00:00.000000')
)
INSERT INTO bookings (room_id, guest_name, checkin_dttm, checkout_dttm)
SELECT rooms.id, sample_bookings.guest_name,
       sample_bookings.checkin_dttm, sample_bookings.checkout_dttm
FROM sample_bookings
JOIN rooms ON rooms.name = sample_bookings.room_name
WHERE NOT EXISTS (SELECT 1 FROM bookings);
