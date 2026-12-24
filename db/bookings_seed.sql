-- Seed data for bookings table
WITH sample_pairs (ordinal, room_name, user_email) AS (
    VALUES
        (0, 'Sunny Downtown Apartment', 'olivia.bennett@example.com'),
        (1, 'Riverside City Apartment', 'liam.carter@example.com'),
        (2, 'Garden View Apartment', 'ava.patel@example.com'),
        (3, 'Historic District Flat', 'noah.williams@example.com'),
        (4, 'Harbor View Apartment', 'sophia.nguyen@example.com'),
        (5, 'Parkside Family Apartment', 'ethan.martinez@example.com'),
        (6, 'Modern Midtown Apartment', 'isabella.taylor@example.com'),
        (7, 'Bright Corner Apartment', 'mason.robinson@example.com'),
        (8, 'Old Town Walk-up', 'mia.thompson@example.com'),
        (9, 'Lakefront Apartment', 'lucas.kim@example.com'),
        (10, 'Beachfront Balcony Condo', 'amelia.garcia@example.com'),
        (11, 'Downtown High-rise Condo', 'james.wilson@example.com'),
        (12, 'Lakeside Retreat Condo', 'charlotte.davis@example.com'),
        (13, 'Ski Village Condo', 'benjamin.clark@example.com'),
        (14, 'Marina View Condo', 'harper.lewis@example.com'),
        (15, 'City Center Condo', 'henry.walker@example.com'),
        (16, 'Palm Garden Condo', 'evelyn.hall@example.com'),
        (17, 'Sunset Bay Condo', 'alexander.young@example.com'),
        (18, 'Mountain Lodge Condo', 'abigail.allen@example.com'),
        (19, 'Waterfront Corner Condo', 'daniel.wright@example.com'),
        (20, 'Maple Street Family House', 'emily.scott@example.com'),
        (21, 'Cozy Garden Cottage', 'matthew.green@example.com'),
        (22, 'Coastal Family House', 'elizabeth.baker@example.com'),
        (23, 'Woodland Cabin House', 'joseph.adams@example.com'),
        (24, 'Lake House with Deck', 'sofia.nelson@example.com'),
        (25, 'Sunny Suburban House', 'david.hill@example.com'),
        (26, 'Historic Townhouse', 'avery.campbell@example.com'),
        (27, 'Mountain Trail House', 'samuel.mitchell@example.com'),
        (28, 'Farmhouse with Orchard', 'ella.roberts@example.com'),
        (29, 'Quiet Garden Bungalow', 'sebastian.turner@example.com'),
        (30, 'Downtown Artist Studio', 'scarlett.phillips@example.com'),
        (31, 'Bright Garden Studio', 'jack.parker@example.com'),
        (32, 'Harbor View Studio', 'grace.evans@example.com'),
        (33, 'Old Town Studio', 'owen.edwards@example.com'),
        (34, 'Parkside Studio', 'chloe.collins@example.com'),
        (35, 'City Loft Studio', 'julian.stewart@example.com'),
        (36, 'Beach Walk Studio', 'victoria.morris@example.com'),
        (37, 'Courtyard Studio', 'gabriel.rogers@example.com'),
        (38, 'Mountain View Studio', 'aria.reed@example.com'),
        (39, 'Riverside Studio', 'leo.cook@example.com'),
        (40, 'Ocean Breeze Villa', 'lily.morgan@example.com'),
        (41, 'Hillside Pool Villa', 'isaac.bell@example.com'),
        (42, 'Tuscan Garden Villa', 'hannah.murphy@example.com'),
        (43, 'Palm Grove Villa', 'nathan.bailey@example.com'),
        (44, 'Clifftop Sunset Villa', 'zoe.rivera@example.com'),
        (45, 'Lakeside Villa Retreat', 'caleb.cooper@example.com'),
        (46, 'Olive Grove Villa', 'nora.richardson@example.com'),
        (47, 'Secluded Beach Villa', 'ryan.cox@example.com'),
        (48, 'Mountain View Villa', 'layla.howard@example.com'),
        (49, 'Courtyard Pool Villa', 'elijah.ward@example.com')
),
rounds (round_number) AS (
    VALUES (0), (1), (2), (3), (4)
),
sample_bookings AS (
    SELECT room_pair.room_name, user_pair.user_email,
           round_number * 65 + (room_pair.ordinal * 7 % 50) AS start_day,
           1 + ((room_pair.ordinal * 3 + round_number) % 7) AS nights,
           14 + ((room_pair.ordinal + round_number) % 3) AS checkin_hour,
           10 + ((room_pair.ordinal + round_number) % 3) AS checkout_hour
    FROM sample_pairs AS room_pair
    CROSS JOIN rounds
    JOIN sample_pairs AS user_pair
        ON user_pair.ordinal = (room_pair.ordinal + round_number * 11) % 50
)
INSERT INTO bookings (room_id, user_id, checkin_dttm, checkout_dttm)
SELECT (SELECT id FROM rooms WHERE name = sample_bookings.room_name),
       (SELECT id FROM users WHERE email = sample_bookings.user_email),
       datetime('2026-01-05', printf('+%d days', start_day),
                printf('+%d hours', checkin_hour)) || '.000000',
       datetime('2026-01-05', printf('+%d days', start_day + nights),
                printf('+%d hours', checkout_hour)) || '.000000'
FROM sample_bookings
WHERE NOT EXISTS (SELECT 1 FROM bookings);
