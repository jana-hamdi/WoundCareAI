PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS doctors (
    doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS patients (
    patient_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT,
    email TEXT NOT NULL UNIQUE,
    password_hash TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS doctor_patient (
    doctor_id INTEGER NOT NULL,
    patient_id INTEGER NOT NULL,
    assigned_at TEXT NOT NULL DEFAULT (datetime('now')),
    PRIMARY KEY (doctor_id, patient_id),
    FOREIGN KEY (doctor_id) REFERENCES doctors(doctor_id) ON DELETE CASCADE,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS wounds (
    wound_id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER NOT NULL,
    body_location TEXT NOT NULL,
    FOREIGN KEY (patient_id) REFERENCES patients(patient_id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS calibration_profiles (
    calibration_id INTEGER PRIMARY KEY AUTOINCREMENT,
    wound_id INTEGER NOT NULL,
    pixels_per_cm_x REAL NOT NULL,
    pixels_per_cm_y REAL NOT NULL,
    calibration_status TEXT NOT NULL DEFAULT 'valid',
    reference_length_cm REAL NOT NULL,
    reference_width_cm REAL NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now')),
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    FOREIGN KEY (wound_id) REFERENCES wounds(wound_id) ON DELETE CASCADE
);

CREATE UNIQUE INDEX IF NOT EXISTS uq_active_calibration_per_wound
ON calibration_profiles(wound_id) WHERE is_active = 1;

CREATE TABLE IF NOT EXISTS visits (
    visit_id INTEGER PRIMARY KEY AUTOINCREMENT,
    wound_id INTEGER NOT NULL,
    visit_date TEXT NOT NULL,
    capture_method TEXT NOT NULL CHECK (capture_method IN ('home', 'clinic')),
    calibration_method TEXT NOT NULL DEFAULT 'none'
        CHECK (calibration_method IN ('coin', 'doctor_measurement', 'none')),
    calibration_status TEXT,
    clinic_calibration_id INTEGER,
    original_image_path TEXT NOT NULL,
    mask_path TEXT,
    overlay_path TEXT,
    pixel_area INTEGER,
    area_cm2 REAL,
    color_distribution TEXT,
    doctor_notes TEXT,
    FOREIGN KEY (wound_id) REFERENCES wounds(wound_id) ON DELETE CASCADE,
    FOREIGN KEY (clinic_calibration_id)
        REFERENCES calibration_profiles(calibration_id) ON DELETE SET NULL,
    CHECK (capture_method <> 'home' OR clinic_calibration_id IS NULL),
    CHECK (capture_method <> 'home' OR calibration_method IN ('coin', 'none'))
);

CREATE TRIGGER IF NOT EXISTS trg_visit_calibration_same_wound_ins
BEFORE INSERT ON visits
WHEN NEW.clinic_calibration_id IS NOT NULL
BEGIN
    SELECT RAISE(ABORT, 'Calibration profile belongs to a different wound')
    WHERE (
        SELECT wound_id FROM calibration_profiles
        WHERE calibration_id = NEW.clinic_calibration_id
    ) IS NOT NEW.wound_id;
END;

CREATE TRIGGER IF NOT EXISTS trg_visit_calibration_same_wound_upd
BEFORE UPDATE OF wound_id, clinic_calibration_id ON visits
WHEN NEW.clinic_calibration_id IS NOT NULL
BEGIN
    SELECT RAISE(ABORT, 'Calibration profile belongs to a different wound')
    WHERE (
        SELECT wound_id FROM calibration_profiles
        WHERE calibration_id = NEW.clinic_calibration_id
    ) IS NOT NEW.wound_id;
END;

CREATE INDEX IF NOT EXISTS idx_patients_name ON patients(name);
CREATE INDEX IF NOT EXISTS idx_wounds_patient ON wounds(patient_id);
CREATE INDEX IF NOT EXISTS idx_calibration_wound ON calibration_profiles(wound_id);
CREATE INDEX IF NOT EXISTS idx_visits_wound_date ON visits(wound_id, visit_date);
CREATE INDEX IF NOT EXISTS idx_doctor_patient_patient ON doctor_patient(patient_id);
