CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    role TEXT NOT NULL CHECK (
        role IN ('Resident', 'CityServiceWorker')
    )
);

CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE IF NOT EXISTS reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    description TEXT NOT NULL CHECK (
        length(trim(description)) > 0
    ),
    status TEXT NOT NULL DEFAULT 'Submitted' CHECK (
        status IN (
            'Submitted',
            'Accepted',
            'InProgress',
            'Resolved',
            'Rejected'
        )
    ),
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (category_id) REFERENCES categories(id)
);

CREATE TABLE IF NOT EXISTS locations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_id INTEGER NOT NULL UNIQUE,
    address TEXT NOT NULL CHECK (
        length(trim(address)) > 0
    ),
    latitude REAL NOT NULL CHECK (
        latitude BETWEEN -90 AND 90
    ),
    longitude REAL NOT NULL CHECK (
        longitude BETWEEN -180 AND 180
    ),

    FOREIGN KEY (report_id)
        REFERENCES reports(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS attachments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_id INTEGER NOT NULL,
    file_path TEXT NOT NULL,
    uploaded_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (report_id)
        REFERENCES reports(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS status_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    report_id INTEGER NOT NULL,
    user_id INTEGER NOT NULL,
    previous_status TEXT NOT NULL CHECK (
        previous_status IN (
            'Submitted',
            'Accepted',
            'InProgress',
            'Resolved',
            'Rejected'
        )
    ),
    new_status TEXT NOT NULL CHECK (
        new_status IN (
            'Submitted',
            'Accepted',
            'InProgress',
            'Resolved',
            'Rejected'
        )
    ),
    changed_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,

    FOREIGN KEY (report_id)
        REFERENCES reports(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id)
);

-- Initial users for demonstration

INSERT OR IGNORE INTO users (id, name, email, role)
VALUES
    (1, 'Resident One', 'resident@example.com', 'Resident'),
    (2, 'Resident Two', 'resident2@example.com', 'Resident'),
    (3, 'City Worker', 'worker@example.com', 'CityServiceWorker');

-- Initial problem categories

INSERT OR IGNORE INTO categories (id, name)
VALUES
    (1, 'Road Damage'),
    (2, 'Street Lighting'),
    (3, 'Waste'),
    (4, 'Other');