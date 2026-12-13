-- Wound Tracking Database (SQLite)
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS doctors (
    doctor_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS patients (
    patient_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    name          TEXT NOT NULL,
    phone         TEXT,
    email         TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
);

-- Access control: a doctor can only see patients linked here
CREATE TABLE IF NOT EXISTS doctor_patient (
    doctor_id   INTEGER NOT NULL,
    patient_id  INTEGER NOT NULL,
    assigned_at TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (doctor_id, patient_id),
    FOREIGN KEY (doctor_id)  REFERENCES doctors(doctor_id)   ON DELETE CASCADE,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS wounds (
    wound_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id    INTEGER NOT NULL,
    body_location TEXT NOT NULL,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS visits (
    visit_id            INTEGER PRIMARY KEY AUTOINCREMENT,
    wound_id            INTEGER NOT NULL,
    visit_date          TEXT NOT NULL,          -- ISO format: YYYY-MM-DD HH:MM:SS
    original_image_path TEXT NOT NULL,
    mask_path           TEXT,
    overlay_path        TEXT,
    pixel_area          INTEGER,
    area_cm2            REAL,
    color_distribution  TEXT,                   -- JSON, e.g. {"red":60,"yellow":30,"black":10}
    doctor_notes        TEXT,
    FOREIGN KEY (wound_id) REFERENCES wounds(wound_id) ON DELETE CASCADE
);

-- One calibration profile per visit (1:1)
CREATE TABLE IF NOT EXISTS calibration_profiles (
    calibration_id INTEGER PRIMARY KEY AUTOINCREMENT,
    visit_id       INTEGER NOT NULL UNIQUE,
    method         TEXT,
    status         TEXT,
    pixels_per_cm  REAL,
    FOREIGN KEY (visit_id) REFERENCES visits(visit_id) ON DELETE CASCADE
);

-- Indexes for common lookups
CREATE INDEX IF NOT EXISTS idx_patients_name ON patients(name);
CREATE INDEX IF NOT EXISTS idx_wounds_patient ON wounds(patient_id);
CREATE INDEX IF NOT EXISTS idx_visits_wound_date ON visits(wound_id, visit_date);
CREATE INDEX IF NOT EXISTS idx_doctor_patient_patient ON doctor_patient(patient_id);

-- Example: search a patient and list all their visits by date,
-- only if the logged-in doctor (:doctor_id) is allowed to see them
-- SELECT p.name, w.body_location, v.visit_date, v.area_cm2, v.doctor_notes
-- FROM patients p
-- JOIN doctor_patient dp ON dp.patient_id = p.patient_id AND dp.doctor_id = :doctor_id
-- JOIN wounds w ON w.patient_id = p.patient_id
-- JOIN visits v ON v.wound_id = w.wound_id
-- WHERE p.name LIKE '%' || :search || '%'
-- ORDER BY v.visit_date;