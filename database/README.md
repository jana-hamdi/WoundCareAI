# WoundCareAI Database (SQLite)

This document explains what was built for the project's database and how any team member can create and test it locally.

## 1. Overview

The database is designed with **SQLite**. It stores doctors, patients, wounds and visits, along with the calibration data for each visit.

| File | Description |
|---|---|
| `database/schema.sql` | `CREATE TABLE` statements (the schema) |
| `database/woundcare.db` | Generated database file (**not pushed to GitHub**) |
| `database/wound_tracking_erd.pdf` | ERD diagram |

## 2. Tables

### `doctors`
| Column | Type | Notes |
|---|---|---|
| `doctor_id` | INTEGER | PK, AUTOINCREMENT |
| `name` | TEXT | NOT NULL |
| `email` | TEXT | NOT NULL, UNIQUE |
| `password_hash` | TEXT | NOT NULL |

### `patients`
| Column | Type | Notes |
|---|---|---|
| `patient_id` | INTEGER | PK, AUTOINCREMENT |
| `name` | TEXT | NOT NULL |
| `phone` | TEXT | Optional |
| `email` | TEXT | NOT NULL, UNIQUE |
| `password_hash` | TEXT | NOT NULL (patients can log in) |

### `doctor_patient`
A link table that defines which patients each doctor is allowed to see (access control).

| Column | Type | Notes |
|---|---|---|
| `doctor_id` | INTEGER | PK, FK → `doctors` |
| `patient_id` | INTEGER | PK, FK → `patients` |
| `assigned_at` | TEXT | Defaults to the time of insertion |

### `wounds`
Links a wound to a patient and its location on the body.

| Column | Type | Notes |
|---|---|---|
| `wound_id` | INTEGER | PK, AUTOINCREMENT |
| `patient_id` | INTEGER | FK → `patients` |
| `body_location` | TEXT | Where the wound is on the body |

### `calibration_profiles`
Clinic calibration profile. It belongs to **one wound** (not to a visit, and not to the whole patient). The first clinic visit creates it from the doctor's measured length and width, and later clinic visits of the same wound reuse it.

| Column | Type | Notes |
|---|---|---|
| `calibration_id` | INTEGER | PK, AUTOINCREMENT |
| `wound_id` | INTEGER | FK → `wounds`, NOT NULL |
| `pixels_per_cm_x` | REAL | Pixels per cm (horizontal) |
| `pixels_per_cm_y` | REAL | Pixels per cm (vertical) |
| `calibration_status` | TEXT | e.g. `valid` / `needs_review` / `invalid` |
| `reference_length_cm` | REAL | Doctor-measured length |
| `reference_width_cm` | REAL | Doctor-measured width |
| `created_at` | TEXT | Defaults to the time of insertion |
| `is_active` | INTEGER | `1` = active profile, `0` = old profile (kept for history) |

Only **one active profile per wound** is allowed (enforced by a partial unique index).

### `visits`
Each visit for a given wound.

| Column | Type | Notes |
|---|---|---|
| `visit_id` | INTEGER | PK, AUTOINCREMENT |
| `wound_id` | INTEGER | FK → `wounds` |
| `visit_date` | TEXT | Format: `YYYY-MM-DD HH:MM:SS` |
| `capture_method` | TEXT | `home` or `clinic` |
| `calibration_method` | TEXT | `coin`, `doctor_measurement` or `none` |
| `calibration_status` | TEXT | Status of the calibration used for this visit |
| `clinic_calibration_id` | INTEGER | FK → `calibration_profiles`, nullable. Profile used by clinic visits (audit trail) |
| `original_image_path` | TEXT | Path to the original image |
| `mask_path` | TEXT | Path to the mask |
| `overlay_path` | TEXT | Path to the overlay |
| `pixel_area` | INTEGER | Area in pixels |
| `area_cm2` | REAL | Area in cm² |
| `color_distribution` | TEXT | JSON, e.g. `{"red":60,"yellow":30,"black":10}` |
| `doctor_notes` | TEXT | Doctor's notes |

## 3. Relationships

```
doctors  1 ──< N  doctor_patient  N >── 1  patients
patients 1 ──< N  wounds
wounds   1 ──< N  visits
wounds   1 ──< N  calibration_profiles   (one active per wound)
calibration_profiles 1 ──< N visits     (clinic visits only, optional)
```

- A doctor can follow many patients, and a patient can be followed by many doctors (many-to-many through `doctor_patient`).
- A patient can have many wounds, and a wound can have many visits.
- Calibration belongs to a **wound**: each wound has one active clinic calibration profile, and different wounds of the same patient have separate profiles.
- A clinic visit stores the `clinic_calibration_id` it used, so results can be audited. A home visit uses coin calibration for its own image and never references a clinic profile.
- All foreign keys use `ON DELETE CASCADE`: deleting a patient also deletes their wounds and visits.

## 4. Design Decisions

- **Access control:** SQLite has no user roles, so permissions are enforced through the `doctor_patient` table. Every query that returns patient data must `JOIN` it using the logged-in doctor's `doctor_id`.
- **Calibration per wound:** the clinic profile is created once from the doctor's measurements and reused by later clinic visits. Each visit also records which `calibration_method` / `calibration_status` it used.
- **Safety rules in the schema:** a home visit cannot reference a clinic profile, and a visit can only reference a profile of its own wound (trigger).
- **Recalibration:** if the capture setup changes, set the old profile `is_active = 0` and insert a new one. Never silently reuse an invalid scale.
- **Passwords:** only `password_hash` is stored, never the plain password.
- **Dates:** stored as TEXT in ISO format so sorting by date works correctly.
- **Indexes:** added on patient name, `wounds.patient_id`, and `visits(wound_id, visit_date)`, and `calibration_profiles(wound_id)` to speed up search and date ordering.

## 5. Creating the Database

From the VS Code terminal (PowerShell), in the project root:

1. Check that SQLite works:
   ```powershell
   python -c "import sqlite3; print(sqlite3.sqlite_version)"
   ```
2. Create the database from the schema file:
   ```powershell
   python -c "import sqlite3; c=sqlite3.connect('database/woundcare.db'); c.executescript(open('database/schema.sql', encoding='utf-8').read()); print('Done')"
   ```
3. Verify that the tables were created:
   ```powershell
   python -c "import sqlite3; c=sqlite3.connect('database/woundcare.db'); print(c.execute('select name from sqlite_master').fetchall())"
   ```
   You should see the six tables, plus `sqlite_sequence` and the indexes. This is expected.

> **Schema changed?** `CREATE TABLE IF NOT EXISTS` does not modify existing tables. If you already created `woundcare.db` from an older `schema.sql`, delete `database/woundcare.db` and run step 2 again (only safe while it holds no real data).

> To browse the tables visually, open `woundcare.db` in DB Browser for SQLite or the SQLite extension in VS Code.

## 6. Important Notes

- **`PRAGMA foreign_keys = ON;`** must run on **every new connection**, because SQLite ignores foreign keys without it. It is at the top of `schema.sql`, but it must also be set in the Python code whenever a connection is opened:
  ```python
  conn = sqlite3.connect("database/woundcare.db")
  conn.execute("PRAGMA foreign_keys = ON")
  ```
- **Red squiggles in VS Code:** if the *SQL Server (mssql)* extension is active, it treats `schema.sql` as T-SQL and shows false errors. They can be ignored, or the extension can be disabled for this workspace.
- **GitHub:** only `database/schema.sql` is pushed. `woundcare.db` is not pushed; each member generates their own copy from the schema. Add this line to `.gitignore`:
  ```
  *.db
  ```

## 7. Example Query

Search for a patient and list all their visits ordered by date, only if the doctor (`:doctor_id`) is allowed to see them:

```sql
SELECT p.name, w.body_location, v.visit_date, v.area_cm2, v.doctor_notes
FROM patients p
JOIN doctor_patient dp ON dp.patient_id = p.patient_id AND dp.doctor_id = :doctor_id
JOIN wounds w ON w.patient_id = p.patient_id
JOIN visits v ON v.wound_id = w.wound_id
WHERE p.name LIKE '%' || :search || '%'
ORDER BY v.visit_date;
```
