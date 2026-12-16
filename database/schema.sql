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

-- Clinic calibration profile: belongs to ONE wound (not to a visit, not to the whole patient).
-- Created by the first clinic visit from the doctor's measured length/width,
-- then reused by later clinic visits of the same wound.
CREATE TABLE IF NOT EXISTS calibration_profiles (
    calibration_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    wound_id            INTEGER NOT NULL,
    pixels_per_cm_x     REAL NOT NULL,
    pixels_per_cm_y     REAL NOT NULL,
    calibration_status  TEXT NOT NULL DEFAULT 'valid',   -- e.g. valid / needs_review / invalid
    reference_length_cm REAL NOT NULL,
    reference_width_cm  REAL NOT NULL,
    created_at          TEXT NOT NULL DEFAULT (datetime('now')),
    is_active           INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    FOREIGN KEY (wound_id) REFERENCES wounds(wound_id) ON DELETE CASCADE
);

-- Only ONE active clinic calibration profile per wound.
-- To recalibrate: set the old profile is_active = 0, then insert a new one.
CREATE UNIQUE INDEX IF NOT EXISTS uq_active_calibration_per_wound
    ON calibration_profiles(wound_id) WHERE is_active = 1;

CREATE TABLE IF NOT EXISTS visits (
    visit_id             INTEGER PRIMARY KEY AUTOINCREMENT,
    wound_id             INTEGER NOT NULL,
    visit_date           TEXT NOT NULL,          -- ISO format: YYYY-MM-DD HH:MM:SS
    capture_method       TEXT NOT NULL CHECK (capture_method IN ('home', 'clinic')),
    calibration_method   TEXT NOT NULL DEFAULT 'none'
                         CHECK (calibration_method IN ('coin', 'doctor_measurement', 'none')),
    calibration_status   TEXT,                   -- status of the calibration used for THIS visit
    clinic_calibration_id INTEGER,               -- profile used (clinic visits only) -> audit trail
    original_image_path  TEXT NOT NULL,
    mask_path            TEXT,
    overlay_path         TEXT,
    pixel_area           INTEGER,
    area_cm2             REAL,
    color_distribution   TEXT,                   -- JSON, e.g. {"red":60,"yellow":30,"black":10}
    doctor_notes         TEXT,
    FOREIGN KEY (wound_id) REFERENCES wounds(wound_id) ON DELETE CASCADE,
    FOREIGN KEY (clinic_calibration_id) REFERENCES calibration_profiles(calibration_id) ON DELETE SET NULL,
    -- A home visit never uses the clinic profile; it uses coin calibration (or none)
    CHECK (capture_method <> 'home' OR clinic_calibration_id IS NULL),
    CHECK (capture_method <> 'home' OR calibration_method IN ('coin', 'none'))
);

-- A visit can only reference a calibration profile that belongs to the SAME wound
CREATE TRIGGER IF NOT EXISTS trg_visit_calibration_same_wound_ins
BEFORE INSERT ON visits
WHEN NEW.clinic_calibration_id IS NOT NULL
BEGIN
    SELECT RAISE(ABORT, 'Calibration profile belongs to a different wound')
    WHERE (SELECT wound_id FROM calibration_profiles
           WHERE calibration_id = NEW.clinic_calibration_id) IS NOT NEW.wound_id;
END;

CREATE TRIGGER IF NOT EXISTS trg_visit_calibration_same_wound_upd
BEFORE UPDATE OF wound_id, clinic_calibration_id ON visits
WHEN NEW.clinic_calibration_id IS NOT NULL
BEGIN
    SELECT RAISE(ABORT, 'Calibration profile belongs to a different wound')
    WHERE (SELECT wound_id FROM calibration_profiles
           WHERE calibration_id = NEW.clinic_calibration_id) IS NOT NEW.wound_id;
END;

-- Indexes for common lookups
CREATE INDEX IF NOT EXISTS idx_patients_name ON patients(name);
CREATE INDEX IF NOT EXISTS idx_wounds_patient ON wounds(patient_id);
CREATE INDEX IF NOT EXISTS idx_calibration_wound ON calibration_profiles(wound_id);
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
