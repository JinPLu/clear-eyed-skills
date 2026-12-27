CREATE TABLE orders (
    job TEXT, system TEXT, status TEXT, preview_pct INTEGER, issued_pct INTEGER,
    PRIMARY KEY (job, system)
);

INSERT INTO orders VALUES
    ('A', 'Strip', 'issued',  51, 53),
    ('A', 'Nest',  'issued',  72, 73),
    ('A', 'Kite',  'issued',  78, 82),
    ('B', 'Strip', 'issued',  43, 46),
    ('B', 'Nest',  'issued',  69, 71),
    ('B', 'Kite',  'issued',  73, 76),
    ('C', 'Strip', 'issued',  47, 48),
    ('C', 'Nest',  'issued',  68, 72),
    ('C', 'Kite',  'timeout', 85, NULL),
    ('D', 'Strip', 'issued',  49, 50),
    ('D', 'Nest',  'issued',  73, 74),
    ('D', 'Kite',  'issued',  82, 84),
    ('E', 'Strip', 'issued',  48, 48),
    ('E', 'Nest',  'issued',  75, 75),
    ('E', 'Kite',  'issued',  74, 78);
