# WoundCare AI

## Main Project README & One-Day Integration Guide

> **Project status:** Integration prototype. The AI engine and frontend
> have working components, while backend/database integration and
> end-to-end testing still need to be completed.
>
> **Important:** This README distinguishes between (1) components
> already present in the shared project context, (2) frontend behavior
> verified from the supplied `WoundCareAI-Frontend-Doctor-Flow.zip`, and
> (3) decisions/contracts the team must agree on. Do not treat
> placeholder endpoints or sample data as implemented backend
> functionality.

------------------------------------------------------------------------

## 1. Project Overview

WoundCare AI is a web application prototype for organizing post-surgery
wound follow-up between patients and doctors.

The system is intended to let patients submit wound photos from home and
let doctors review wound images, approximate measurements, color
distribution, notes, and changes across visits.

### Main goals

-   Reduce the need for repeated in-person visits when a suitable home
    photo can be reviewed.
-   Keep each wound's visits in one chronological history.
-   Estimate wound area from segmentation plus a scale reference.
-   Support two image-capture workflows:
    -   **Home:** the patient includes an Egyptian one-pound coin as a
        scale reference. Coin detection is performed for that image.
    -   **Clinic:** the doctor records real wound length and width for
        the initial calibration of that wound. Follow-up clinic visits
        should reuse that wound's saved calibration when the capture
        conditions remain sufficiently consistent.
-   Show approximate area and descriptive color-distribution trends to
    support review. The application does **not** diagnose infection or
    determine clinical healing.

### What the project is not

-   It is not a diagnostic or emergency-care service.
-   AI measurements are estimates, not clinically validated
    measurements.
-   Color percentages are descriptive image analysis, not tissue
    diagnosis.
-   The current demo content must never be confused with real patient
    records.

------------------------------------------------------------------------

## 2. System Architecture

The intended request flow is:

``` text
Patient / Doctor Browser
        |
        v
HTML + CSS + JavaScript Frontend
        |
        | HTTP requests (JSON / multipart image upload)
        v
Flask Backend API
        |
        +--------------------+
        |                    |
        v                    v
AI Service              SQLite Database
        |                    |
        v                    |
Wound Analysis              |
- U-Net segmentation        |
- Coin detection (home)     |
- Clinic calibration        |
- Area calculation          |
- Color distribution        |
        |                    |
        +---------+----------+
                  |
                  v
         API response to frontend
                  |
                  v
      Patient / Doctor dashboard
```

### Responsibilities

  -----------------------------------------------------------------------
  Layer                   Responsibility          Main owner
  ----------------------- ----------------------- -----------------------
  Frontend                Pages, forms, previews, Member 4
                          charts, API calls       

  Backend                 Flask routes,           Member 2
                          validation, sessions,   
                          file handling, AI       
                          service                 

  Database                Users, patient-doctor   Member 3
                          access, wounds, visits, 
                          calibration records     

  AI Engine               Segmentation, coin      Member 1
                          detection, calibration, 
                          area and color analysis 
  -----------------------------------------------------------------------

The frontend must not call the AI model or Roboflow directly. All image
analysis must go through the backend.

------------------------------------------------------------------------

## 3. Repository Layout

The AI project is known to contain the following paths. The frontend was
supplied as a separate ZIP folder named `woundcare-frontend/`. The
backend folder names should be confirmed against the actual shared
repository before changing this section.

``` text
WoundCareAI/
|
|-- src/
|   |-- model.py
|   |-- train.py
|   |-- predict.py
|   |-- wound_analysis.py
|   |-- doctor_calibration.py
|   |-- coin_measurement.py
|   |-- color_analysis.py
|   |-- analysis.py
|
|-- models/
|   |-- best_model.pth              # local model weights; may be Git-ignored
|
|-- data/
|   |-- raw/                        # dataset; do not commit
|   |-- sample_coin.jpg             # non-patient sample, if retained
|
|-- tests/
|   |-- test_core_pipeline.py
|   |-- test_doctor_calibration.py  # if present in current checkout
|
|-- outputs/                        # generated masks, overlays, reports; do not commit
|-- uploads/                        # uploaded images; do not commit
|-- database/                       # SQLite database / schema, if used here
|-- woundcare-frontend/             # supplied frontend folder
|   |-- index.html
|   |-- login.html
|   |-- register.html
|   |-- patient.html
|   |-- patient-history.html
|   |-- doctor.html
|   |-- doctor-patient.html
|   |-- doctor-analysis.html
|   |-- doctor-profile.html
|   |-- css/style.css
|   |-- js/api.js
|   |-- js/auth.js
|   |-- js/register.js
|   |-- js/patient.js
|   |-- js/doctor.js
|   |-- js/doctor-patient.js
|   |-- js/doctor-analysis.js
|
|-- requirements.txt
|-- README.md
|-- TEAM_HANDOFF.md                 # if present
|-- TESTING.md                      # if present
|-- .gitignore
|-- .env                            # local only; NEVER commit
```

**Before the team starts:** run `git ls-files` and compare the actual
repository tree with this guide. Do not create duplicate folders just
because a path is shown here as an intended location.

------------------------------------------------------------------------

## 4. Current Implementation Status

### 4.1 AI Engine --- Member 1

The AI implementation already includes:

-   U-Net segmentation with a ResNet34 encoder.
-   `src/predict.py` model loading/inference, updated to cache the
    loaded model instead of loading it for every request.
-   `src/wound_analysis.py` orchestration for wound analysis.
-   Coin detection through the Roboflow inference service for the
    one-pound coin workflow.
-   Coin exclusion from the wound mask.
-   Approximate area calculation.
-   Doctor/clinic calibration helper functions in
    `src/doctor_calibration.py`.
-   Descriptive color distribution.
-   Unique output filenames for analysis artifacts, including original
    image copy, mask, and overlay.
-   Automated tests for core pipeline and calibration behavior.

Previously observed development results (not clinical validation):

-   Dataset split used during training: 485 training images and 122
    validation images.
-   Validation Dice was approximately 0.81 and IoU approximately 0.71 in
    the reported run.
-   These metrics describe segmentation on that validation split only.
    They do not prove clinical accuracy or measurement accuracy.

#### AI files and responsibilities

  -----------------------------------------------------------------------
  File                                Responsibility
  ----------------------------------- -----------------------------------
  `src/model.py`                      Model architecture

  `src/train.py`                      Training script

  `src/predict.py`                    Load cached model and predict a
                                      wound mask

  `src/wound_analysis.py`             Main image-analysis pipeline

  `src/doctor_calibration.py`         Create/use doctor-measured clinic
                                      calibration

  `src/coin_measurement.py`           Detect and measure coin reference

  `src/color_analysis.py`             Descriptive color distribution

  `src/analysis.py`                   Pixel area and calibrated area
                                      calculations
  -----------------------------------------------------------------------

#### Important AI integration requirements

1.  The Flask process should load the segmentation model once and reuse
    it. Do not reload weights for every request.
2.  The backend AI service must pass the selected calibration mode and
    any saved clinic profile into `analyze_wound_image()`.
3.  The AI analysis identifier must not be confused with the database's
    `visit_id`. If the AI returns a UUID, call it `analysis_id`.
4.  The AI should return structured values and artifact paths/URLs. The
    backend is responsible for storing records and making image
    artifacts accessible to authorized users.
5.  Never expose the Roboflow API key to browser JavaScript.
6.  A local `.env` file is required for the Roboflow key during local
    development. Each developer should use their own authorized key or
    an approved shared secret-management arrangement.

### 4.2 Frontend --- Member 4

The supplied frontend ZIP contains these pages:

  Page                     Purpose
  ------------------------ ----------------------------------------------
  `index.html`             Public landing page
  `login.html`             Login UI
  `register.html`          Registration UI
  `patient.html`           Patient dashboard and home image upload
  `patient-history.html`   Visit history and home/clinic filter
  `doctor.html`            Doctor dashboard and patient list
  `doctor-patient.html`    Patient record, chart, and clinic visit form
  `doctor-analysis.html`   Analysis and chart view
  `doctor-profile.html`    Doctor profile UI

Frontend assets:

-   `css/style.css`: shared responsive styling.
-   `js/api.js`: `API_BASE`, `apiRequest()`, and `formatArea()`.
-   `js/auth.js`: login behavior.
-   `js/register.js`: registration behavior.
-   `js/patient.js`: image validation, preview, upload, and analysis
    rendering.
-   `js/doctor.js`: dashboard request, patient table, search, clinic
    form.
-   `js/doctor-patient.js`: patient record clinic form and illustrative
    chart.
-   `js/doctor-analysis.js`: illustrative charts.

#### What is already good

-   Clear patient and doctor page separation.
-   Responsive styling and consistent visual identity.
-   Image preview and client-side file checks.
-   Shared API helper.
-   Patient history filter UI.
-   Doctor patient search UI.
-   Chart layouts.
-   Demo content is marked as illustrative in several places.

#### Frontend limitations that must be addressed

-   `DEMO_MODE` in `js/auth.js` is currently `true`. Login bypasses real
    authentication and redirects to a dashboard. It must only be turned
    off after the real backend login endpoint and session behavior are
    ready.
-   `register.js` calls `/auth/register`, but this is only a frontend
    expectation until Member 2 confirms and implements the matching
    route.
-   `patient.js` posts to `/visits/analyze` with `image` and
    `calibration_method=coin`. It currently does not include a selected
    `wound_id`; agree how the patient selects an existing wound or
    creates one.
-   `doctor.js` and `doctor-patient.js` post `patient_id`, doctor
    length/width, notes, and `calibration_method='doctor'` to
    `/visits/clinic`. This is not yet aligned with the intended
    wound-specific follow-up workflow.
-   The clinic form currently asks for length and width on every clinic
    visit. The intended behavior is to request these measurements only
    when creating the initial calibration for that wound. Later visits
    should reuse the saved profile if capture conditions remain
    consistent.
-   The frontend uses sample patient records, sample chart values,
    sample timeline entries, and illustrative image tiles. Replace them
    with authorized API data. Do not present samples as real.
-   `doctor-analysis.js` currently renders fixed sample chart data. It
    needs real visit-history data.
-   The API helper expects JSON responses and uses
    `credentials: 'include'`; backend CORS/session settings must match
    this if frontend and backend run on different origins.
-   `doctor-profile.html` is currently a UI page; confirm whether
    profile saving is required for the one-day deliverable.
-   The frontend uses a 10 MB image limit, while the previously shared
    backend validation code used 5 MB. Choose one limit and enforce it
    on both sides. The server-side limit is authoritative.
-   Frontend accepts JPG, PNG, and WebP in the patient upload check. The
    backend must explicitly support the same formats or the frontend
    must be narrowed to the backend's supported formats.

### 4.3 Backend --- Member 2

The backend code shared for review includes:

-   An `AIServiceError` wrapper around `analyze_wound_image()`.
-   Image-saving logic using a secure filename and UUID-based stored
    name.
-   Image validation using Pillow and a size limit.
-   Flask authentication and doctor blueprints as scaffolding.
-   Password hashing helper functions.
-   A doctor-required decorator.
-   A SQLite schema with doctors, patients, doctor-patient
    relationships, wounds, visits, and calibration profiles.

The backend routes and database integration were still described as
scaffolding/placeholders in the code shared for review. The team must
inspect the actual current backend branch and mark each route as
implemented only after testing it.

#### Backend service change required

The previously shared AI service wrapper passed:

-   `image_path`
-   `calibration_method`
-   `doctor_length_cm`
-   `doctor_width_cm`

It did not pass the saved `clinic_calibration_profile` or
`camera_setup_id`. Member 2 must coordinate with Member 1 and pass the
profile required for clinic follow-up analysis.

#### Backend security and reliability requirements

-   Load `SECRET_KEY` from environment variables. Never use a known
    development fallback in deployment.
-   Never commit `.env`, API keys, patient images, database files, or
    real patient data.
-   Validate file extension, MIME/content, actual decoded image format,
    and file size on the server.
-   Use safe unique filenames; never trust the uploaded filename as a
    storage path.
-   Return browser-accessible authorized image URLs or authenticated
    image routes, not raw local filesystem paths.
-   Enforce doctor-patient access checks on every patient, wound, visit,
    and image endpoint. Knowing/guessing an ID must not grant access.
-   Use parameterized SQL queries.
-   Enable SQLite foreign keys on every database connection using
    `PRAGMA foreign_keys = ON`.
-   Handle errors without returning secrets, stack traces, or internal
    paths to the browser.
-   Set CORS and cookie/session settings deliberately if frontend and
    backend use different origins.

### 4.4 Database --- Member 3

The previously shared schema contains:

-   `doctors`
-   `patients`
-   `doctor_patient`
-   `wounds`
-   `visits`
-   `calibration_profiles`

The previously shared `visits` table stores image artifact paths, pixel
area, approximate area, color distribution, and notes.

The previously shared calibration table was:

``` sql
CREATE TABLE IF NOT EXISTS calibration_profiles (
    calibration_id INTEGER PRIMARY KEY AUTOINCREMENT,
    visit_id INTEGER NOT NULL UNIQUE,
    method TEXT,
    status TEXT,
    pixels_per_cm REAL,
    FOREIGN KEY (visit_id) REFERENCES visits(visit_id) ON DELETE CASCADE
);
```

This current structure makes each calibration belong to one visit. That
does not directly support reusing a clinic calibration for later visits
of the same wound.

#### Keep the database simple: minimum required adjustment

Do not rebuild the entire database. Preserve the existing users,
doctor-patient relationship, wounds, and visits tables where possible.

The minimum intended relationship is:

``` text
Patient
  |
  +---- Wound A
  |       |
  |       +---- one active clinic calibration profile
  |       |
  |       +---- Visit 1 (initial clinic calibration)
  |       +---- Visit 2 (clinic follow-up reuses profile)
  |       +---- Visit 3 (home photo uses coin calibration)
  |
  +---- Wound B
          |
          +---- separate clinic calibration profile
          +---- its own visits
```

**Calibration belongs to a wound, not to the whole clinic and not merely
to a patient.** One patient can have multiple wounds, and each wound may
need a different calibration.

Minimum database behavior:

1.  Each visit belongs to a `wound_id`.
2.  A clinic calibration profile belongs to one `wound_id`.
3.  The first clinic visit can create the profile from the doctor's
    measured length and width.
4.  A later clinic visit for the same wound references the saved
    profile.
5.  A home visit uses coin calibration for that image. It does not use
    the clinic profile.
6.  Each visit stores which calibration method/status was used. Store
    the profile ID used for clinic visits so the result can be audited.
7.  If the capture setup/conditions change enough to invalidate the
    calibration, the doctor must create/review a new profile rather than
    silently reusing a bad scale.

Suggested logical fields (adapt names to the actual schema; do not
blindly duplicate existing columns):

**Clinic calibration profile** - `calibration_id` primary key -
`wound_id` foreign key - `pixels_per_cm_x` - `pixels_per_cm_y` -
`calibration_status` - `reference_length_cm` - `reference_width_cm` -
`created_at` - optional `is_active` or version field if the team needs
recalibration history

**Visit** - `visit_id` primary key - `wound_id` foreign key -
`capture_method` (`home` or `clinic`) - `calibration_method` (`coin`,
`doctor_measurement`, or `none`) - `calibration_status` - nullable
`clinic_calibration_id` foreign key - `pixel_area` - `area_cm2` - image
artifact references - `color_distribution` - `notes` - timestamp

For the one-day prototype, one active profile per wound is sufficient.
Do not add complicated profile versioning unless the existing
implementation requires it.

------------------------------------------------------------------------

## 5. Agreed User Workflows

### 5.1 Home photo workflow

1.  Patient signs in.
2.  Patient selects the wound being followed (or creates a wound record
    if the product flow supports it).
3.  Patient takes/uploads a supported image with a one-pound coin beside
    the wound, in the same plane as the wound where possible.
4.  Frontend sends the image and `wound_id` to the backend.
5.  Backend validates and stores the image.
6.  Backend calls the AI pipeline with coin calibration.
7.  AI segments the wound, detects/measures the coin, excludes the coin
    area from the wound mask, calculates approximate area, and
    calculates descriptive color distribution.
8.  Backend stores a new visit with `capture_method='home'`,
    `calibration_method='coin'`, the result, and artifact references.
9.  Patient and authorized doctor can view the saved visit.

### 5.2 First clinic visit for a wound

1.  Doctor opens the correct patient and wound.
2.  Doctor captures/uploads the clinic image.
3.  Doctor enters measured wound length and width.
4.  Backend calls AI using doctor measurements to create a clinic
    calibration profile for that `wound_id`.
5.  Backend saves the profile and the initial clinic visit.
6.  The response clearly indicates approximate calibration status.

### 5.3 Clinic follow-up for the same wound

1.  Doctor opens the same wound.
2.  Doctor captures/uploads the follow-up image.
3.  The frontend/backend identifies the existing clinic calibration
    profile for that wound.
4.  AI uses the saved profile; doctor does not re-enter length and width
    on every follow-up.
5.  Backend saves a new visit linked to the same wound and records which
    calibration profile was used.

**Calibration reuse assumption:** reuse is only reasonable when the
relevant imaging conditions remain consistent (camera, distance, angle,
zoom, resolution, and wound positioning/plane). A fixed room by itself
does not guarantee valid calibration.

### 5.4 Different wound for the same patient

A new wound must have its own wound record and its own clinic
calibration. Do not reuse the first wound's calibration for another
wound.

------------------------------------------------------------------------

## 6. API Contract --- Agree Before Connecting Pages

The current frontend README assumes these routes, but they are not
confirmed backend routes. Member 2 must publish the actual route list
and request/response shapes. Prefer keeping the frontend contract below
if it fits the backend without major changes.

Base URL currently configured in `woundcare-frontend/js/api.js`:

``` js
const API_BASE = 'http://127.0.0.1:5000/api';
```

Change this only after the backend team confirms the actual host and
prefix.

### Suggested endpoints

  ------------------------------------------------------------------------------------------------
  Method            Endpoint                             Purpose                 Status
  ----------------- ------------------------------------ ----------------------- -----------------
  POST              `/auth/register`                     Create account          Frontend expects
                                                                                 it; backend must
                                                                                 confirm

  POST              `/auth/login`                        Sign in                 Frontend expects
                                                                                 it; demo mode
                                                                                 currently
                                                                                 bypasses it

  POST              `/auth/logout`                       End session             Agree/implement

  GET               `/auth/me`                           Current signed-in user  Strongly
                                                         and role                recommended

  GET               `/doctor/dashboard`                  Doctor summary and      Frontend expects
                                                         patient list            it; backend must
                                                                                 confirm

  GET               `/patients/{patient_id}/wounds`      List patient's wounds   Needed to select
                                                                                 correct wound

  GET               `/wounds/{wound_id}/visits`          Wound history           Needed for
                                                                                 timeline and
                                                                                 charts

  POST              `/visits/analyze`                    Home coin-calibrated    Frontend
                                                         photo                   currently calls
                                                                                 it but must
                                                                                 include
                                                                                 `wound_id`

  POST              `/visits/clinic`                     Initial clinic          Frontend
                                                         calibration or          currently calls
                                                         follow-up               it with patient
                                                                                 measurements
                                                                                 every time;
                                                                                 change workflow

  GET               `/visits/{visit_id}`                 Visit details           Needed for
                                                                                 analysis page

  GET               `/visits/{visit_id}/images/{kind}`   Authorized              Use authenticated
                                                         original/mask/overlay   access or secure
                                                         image                   URLs
  ------------------------------------------------------------------------------------------------

The team may use different endpoint names. What matters is that all
members agree on one contract and implement the same names and fields.

### Suggested home upload request

`multipart/form-data`:

``` text
image: <image file>
wound_id: <existing wound id>
capture_method: home
calibration_method: coin
```

### Suggested first clinic visit request

`multipart/form-data` or JSON plus image, depending on the backend
design:

``` text
image: <clinic image>
wound_id: <existing wound id>
capture_method: clinic
calibration_method: doctor_measurement
doctor_length_cm: <measured length>
doctor_width_cm: <measured width>
doctor_notes: <optional notes>
```

### Suggested clinic follow-up request

``` text
image: <clinic image>
wound_id: <existing wound id>
capture_method: clinic
calibration_method: saved_profile
doctor_notes: <optional notes>
```

The backend must load the saved profile by `wound_id`. Do not accept
arbitrary client-supplied scale values as trusted calibration.

### Suggested analysis response

``` json
{
  "visit_id": 123,
  "wound_id": 45,
  "capture_method": "home",
  "calibration_method": "coin",
  "calibration_status": "approximate",
  "pixel_area": 130838,
  "area_cm2": 8.37,
  "color_distribution": {
    "red_pink": 99.66,
    "yellow": 0.0,
    "dark": 0.0,
    "other": 0.34
  },
  "original_image_url": "/api/visits/123/images/original",
  "mask_url": "/api/visits/123/images/mask",
  "overlay_url": "/api/visits/123/images/overlay"
}
```

This is a suggested contract, not a claim about the current backend
response. The database owns `visit_id`; an AI UUID, if retained, must
use a different field such as `analysis_id`.

### Suggested dashboard response

``` json
{
  "patient_count": 3,
  "monthly_visits": 8,
  "pending_reviews": 2,
  "patients": [
    {
      "id": 1,
      "name": "Sample Patient",
      "last_visit": "2026-12-16",
      "latest_area_cm2": 7.8,
      "review_status": "Awaiting review"
    }
  ]
}
```

Use synthetic sample values only in development. Real responses must be
generated from authorized database records.

------------------------------------------------------------------------

## 7. One-Day Team Plan

The goal for this day is a reliable end-to-end prototype, not extra
features or a clinically validated product.

### Team ownership

#### Member 1 --- AI Engine (current AI owner)

**Keep responsibility for:** - `src/predict.py` -
`src/wound_analysis.py` - `src/doctor_calibration.py` -
`src/coin_measurement.py` - `src/color_analysis.py` - AI tests and
model-loading behavior

**Tasks for the day:** 1. Confirm the latest AI changes are committed
and pushed. 2. Confirm `analyze_wound_image()` supports: - home coin
calibration; - first clinic calibration from doctor measurements; -
clinic follow-up using a saved profile. 3. Confirm the AI result uses
`analysis_id` rather than conflicting with the database `visit_id`. 4.
Agree with Member 2 on exact function arguments and return fields. 5.
Run the AI tests and one home-photo sample test and one clinic
calibration/follow-up test. 6. Help Member 2 debug AI integration; do
not independently rewrite backend routes.

**Done when:** backend can call the AI function for both home and clinic
modes and receives the expected structured result.

#### Member 2 --- Flask Backend / API

**Owns:** Flask app, blueprints/routes, AI service wrapper, upload
handling, response serialization, authentication/session integration.

**Tasks for the day:** 1. Confirm API base prefix and publish actual
endpoint names. 2. Finish the minimum required routes: - register/login
(or clearly document any deliberately deferred auth); - doctor
dashboard; - home upload/analyze; - initial clinic visit; - clinic
follow-up; - wound visit history. 3. Update AI service wrapper to pass a
saved clinic calibration profile when needed. 4. Validate image content
and size server-side; use the same agreed size/type limits as frontend.
5. Save AI results and artifact references through Member 3's database
functions. 6. Return browser-accessible image URLs, not local disk
paths. 7. Enforce user role and doctor-patient authorization on
protected routes. 8. Test routes with curl/Postman or a small API test
before frontend integration.

**Done when:** all required frontend actions have real API responses and
errors are understandable.

#### Member 3 --- Database

**Owns:** schema, database initialization, query/helper functions,
relationships and persistence.

**Tasks for the day:** 1. Review existing `doctors`, `patients`,
`doctor_patient`, `wounds`, and `visits` tables; preserve them where
possible. 2. Fix calibration ownership so a clinic profile is associated
with a `wound_id`, not one individual visit. 3. Ensure every visit
references a `wound_id`. 4. Make clinic follow-up visits reference the
existing calibration profile. 5. Keep home coin calibration per visit;
do not attach it to the clinic profile. 6. Store the calibration
method/status used for each visit. 7. Enable SQLite foreign keys on
every connection. 8. Provide Member 2 with simple functions for: - get
patient/wounds accessible to current user; - create/get wound; -
create/get clinic calibration profile by wound; - create visit; - get
wound visits; - get doctor dashboard data. 9. Test with one patient
having two wounds to ensure profiles are not shared between wounds.

**Done when:** a first clinic visit creates one profile for a wound and
a later clinic visit reuses it; a home visit records coin calibration
independently.

#### Member 4 --- Frontend

**Owns:** `woundcare-frontend/` pages, styling, JavaScript, integration
and browser testing.

**Tasks for the day:** 1. Keep the current visual design; avoid
redesigning pages. 2. Confirm `API_BASE` with Member 2. 3. Turn off
`DEMO_MODE` only after login works end-to-end. 4. Add wound selection /
`wound_id` to patient upload and doctor record navigation. 5. Update
clinic form: - first clinic visit: show length and width inputs; - later
clinic visit: hide/disable those inputs and submit follow-up using the
saved profile. 6. Match upload file size and supported types to backend
validation. 7. Replace hard-coded patient, visit, chart, color, and
image demo data with API responses. 8. Ensure error/loading/success
states work. 9. Test patient upload, doctor review, history, and clinic
follow-up in the browser.

**Done when:** frontend pages use actual backend responses for the core
patient and doctor workflow.

------------------------------------------------------------------------

## 8. Suggested One-Day Timeline

  -----------------------------------------------------------------------
  Time block              Team activity           Expected output
  ----------------------- ----------------------- -----------------------
  0:00--0:30              All members: pull       One shared contract and
                          latest `main`, run app  task ownership
                          parts, agree API/schema 
                          contract                

  0:30--2:00              Member 3 fixes schema;  Core interfaces ready
                          Member 2 wires          
                          routes/service; Member  
                          1 verifies AI           
                          interface; Member 4     
                          updates wound selection 
                          and forms               

  2:00--4:00              Backend + database      Home and clinic
                          integration; AI call;   requests reach backend
                          frontend API wiring     

  4:00--5:30              End-to-end workflow     Complete core
                          tests and bug fixes     patient-to-doctor flow

  5:30--6:00              Regression, README      Stable shared `main`
                          update, Git             
                          commits/push, demo      
                          preparation             
  -----------------------------------------------------------------------

If the team has less than six hours, prioritize the minimum demo
path: 1. Use one test patient and one wound. 2. Complete one home
coin-calibrated upload. 3. Complete one first clinic calibration. 4.
Complete one clinic follow-up reusing that profile. 5. Show the saved
visit history to the doctor. Defer nonessential profile editing,
advanced analytics, password reset, deployment, and UI polish.

------------------------------------------------------------------------

## 9. Integration Checklist

### Git and environment

-   [ ] Everyone has pulled the latest shared branch.
-   [ ] Each member works on their assigned files/branch.
-   [ ] No one overwrites another member's uncommitted changes.
-   [ ] Python virtual environment is active.
-   [ ] Dependencies are installed.
-   [ ] `.env` exists locally and is not tracked.
-   [ ] Roboflow API key is configured on the backend machine.
-   [ ] Model weights are available at the path expected by
    `predict.py`.
-   [ ] No patient images, raw datasets, local database, outputs, or
    secrets are committed.

### Database

-   [ ] Each patient can have multiple wounds.
-   [ ] Each visit belongs to one wound.
-   [ ] Each wound can have its own clinic calibration.
-   [ ] Clinic follow-up reuses that wound's profile.
-   [ ] Home upload uses coin calibration independently.
-   [ ] Visit stores method/status and profile reference where
    applicable.
-   [ ] Foreign keys are enabled on each SQLite connection.
-   [ ] Doctor can access only assigned/authorized patients.

### Backend

-   [ ] Actual route names are documented.
-   [ ] Request and response schemas are agreed with frontend.
-   [ ] Image validation happens on the server.
-   [ ] AI model loads once per backend process.
-   [ ] AI service passes the saved profile for clinic follow-up.
-   [ ] API returns JSON errors with appropriate HTTP status codes.
-   [ ] Image paths are served through authorized URLs/routes.
-   [ ] Session/CORS settings work with the frontend origin.

### Frontend

-   [ ] Login uses real backend authentication (or demo mode is clearly
    retained for demo only).
-   [ ] Patient selects the correct wound before upload.
-   [ ] Upload sends `wound_id`.
-   [ ] Clinic first-visit form creates calibration.
-   [ ] Clinic follow-up form reuses calibration.
-   [ ] Real visit data populates charts/history.
-   [ ] No sample values are mistaken for real records.
-   [ ] UI handles API errors and loading states.

### Final end-to-end acceptance test

Use synthetic/non-identifiable test data:

-   [ ] Create/login as a test patient.
-   [ ] Create/select one wound.
-   [ ] Upload a home photo with a one-pound coin.
-   [ ] Confirm coin calibration and approximate area result.
-   [ ] Login as an authorized doctor.
-   [ ] Open that patient's wound and view the home visit.
-   [ ] Add the first clinic visit with doctor length and width.
-   [ ] Add a second clinic visit without re-entering length/width.
-   [ ] Confirm the second clinic visit used the saved profile.
-   [ ] Confirm a different wound does not reuse the first wound's
    profile.
-   [ ] Confirm visit history/chart shows saved visits in order.

------------------------------------------------------------------------

## 10. How to Run Locally

### Frontend

1.  Open the `woundcare-frontend` folder in VS Code.
2.  Use the VS Code **Live Server** extension.
3.  Open `index.html`.
4.  Confirm `API_BASE` in `js/api.js` matches the backend host and API
    prefix.
5.  The frontend currently references external CDN resources for Lucide
    icons and Chart.js and Google Fonts; internet access may be needed
    for those assets.

Opening the frontend directly as a `file://` URL is not recommended for
API integration. Use Live Server or serve the frontend through Flask.

### Backend

The exact backend entry-point filename and start command were not
included in the frontend ZIP or the backend snippets reviewed for this
guide. Member 2 must add the confirmed command here, for example:

``` bash
# Replace with the actual entry point used by the repository.
python app.py
```

Do not assume `app.py` exists until you check the repository.

### AI environment

From the project root in PowerShell:

``` powershell
# Activate the existing virtual environment
.\.venv\Scripts\Activate.ps1

# Install project requirements
python -m pip install -r requirements.txt

# Run tests
python -m pytest -q
```

The exact PyTorch/CUDA installation can be hardware-specific. If a
teammate has no compatible NVIDIA GPU, the model may run on CPU if the
code supports it, but inference can be slower.

### Environment variables

Example `.env` keys (use the exact names expected by the backend):

``` env
ROBOFLOW_API_KEY=your_own_key_here
SECRET_KEY=generate_a_long_random_secret
```

Never paste real secrets into GitHub, README files, screenshots, or chat
messages. Do not commit `.env`.

------------------------------------------------------------------------

## 11. Git Collaboration Rules

Before starting work:

``` bash
git status
git pull origin main
```

Recommended approach: each member works on a separate feature branch and
opens a pull request, or the team agrees on strict file ownership if
working directly on `main`.

Example feature branch:

``` bash
git switch -c feature/backend-integration
```

After changes:

``` bash
git status
git add <only-your-files>
git commit -m "Describe the change"
git push -u origin feature/backend-integration
```

Before merging, pull the latest `main` and resolve conflicts carefully.
Never use `git reset --hard`, `git clean -fd`, or `git restore` on
another member's work unless the team explicitly agrees and backups
exist.

### Files that should normally stay out of Git

-   `.env` and all API keys/secrets.
-   `.venv/`.
-   Raw datasets and private patient images.
-   `uploads/` and generated `outputs/`.
-   Local SQLite database files containing user or patient data.
-   Temporary caches and logs.

Model weights: check the dataset/model license before publicly
distributing `best_model.pth`. The training dataset license previously
encountered was described as non-commercial and possibly with additional
no-derivatives terms depending on the source/version. Verify the exact
license and whether redistribution of trained weights is permitted
before committing the weights to a public repository. If uncertain, do
not publish the weights publicly yet.

------------------------------------------------------------------------

## 12. Known Issues / Decisions Still Required

These are the concrete issues found during review of the supplied
frontend and previously shared backend/database snippets:

1.  **Calibration ownership:** current shared schema ties
    `calibration_profiles` to `visit_id` with a unique constraint. This
    does not directly support one reusable clinic profile per wound.
    Adjust this minimally.
2.  **Clinic form:** frontend currently asks for doctor length and width
    on every clinic visit. Change to initial calibration only; later
    clinic visits reuse the saved wound profile.
3.  **Wound selection:** patient upload currently sends no `wound_id`.
    Add wound selection or a clear current-wound context.
4.  **Clinic payload:** frontend currently sends `patient_id`, but visit
    records should be tied to `wound_id`. Backend must resolve and
    authorize the wound.
5.  **AI wrapper:** previously shared wrapper does not pass
    `clinic_calibration_profile` or `camera_setup_id` to the AI
    pipeline. Align it with Member 1's current function signature.
6.  **Identifier collision:** AI-generated UUID must not be called
    `visit_id` if the database creates integer visit IDs. Use
    `analysis_id`.
7.  **Upload limit mismatch:** frontend allows 10 MB; previously shared
    backend validation used 5 MB. Agree one limit.
8.  **Image formats:** frontend checks JPG/PNG/WebP; backend must
    support the same formats or frontend must change.
9.  **Demo data:** replace fixed patient records, visit cards, charts,
    image placeholders, and color percentages with database/API data.
10. **Auth preview mode:** `DEMO_MODE = true` bypasses real login. Do
    not use this as production authentication.
11. **Authorization:** doctor routes must check the doctor-patient
    relationship, not just the user's role.
12. **SQLite foreign keys:** enable on every connection.
13. **Image serving:** backend should return accessible authenticated
    URLs, not raw local filesystem paths.
14. **Profile page:** decide whether doctor profile editing is in scope
    for the deadline; defer if it does not support the main demo.
15. **License:** verify the dataset license before publishing the
    trained model weights.

------------------------------------------------------------------------

## 13. Definition of Done

The one-day prototype is ready for presentation when:

-   The app starts locally using documented commands.
-   A test patient can log in (or the demo limitation is explicitly
    disclosed).
-   A patient can upload a home wound photo with a coin.
-   Backend validates the image and calls the AI engine.
-   The result and image artifacts are saved to the database/storage.
-   An authorized doctor can view the patient and wound record.
-   A first clinic visit can create the wound's clinic calibration.
-   A clinic follow-up can reuse that calibration without asking for
    length/width again.
-   A home visit uses coin calibration, not clinic calibration.
-   The wound history shows visits and approximate area values.
-   Sample/demo data is clearly distinguished from real records.
-   Secrets and real patient data are not in Git.
-   Known limitations are disclosed during the demo.

------------------------------------------------------------------------

## 14. Medical, Privacy, and Data Limitations

-   Use only synthetic, public, or explicitly consented test images
    during development.
-   Do not upload identifiable patient photographs to an external
    inference provider without appropriate consent, institutional
    approval, and privacy review. The Roboflow hosted coin detector may
    transmit the image to an external service depending on its inference
    configuration.
-   Store the minimum necessary patient data and restrict access by role
    and doctor-patient relationship.
-   Measurements must be labelled approximate.
-   Color distribution is not a diagnosis and must not be used alone to
    determine infection, tissue type, or treatment.
-   The model's validation metrics are not clinical validation.
-   Do not use the prototype to make treatment decisions or replace a
    clinician's assessment.

------------------------------------------------------------------------

## 15. Quick Reference: Who Does What?

  -----------------------------------------------------------------------
  Member                  Main ownership          Immediate priority
  ----------------------- ----------------------- -----------------------
  Member 1                AI Engine               Confirm both
                                                  calibration paths and
                                                  AI/backend contract

  Member 2                Flask Backend           Finish routes, AI
                                                  service integration,
                                                  secure image handling

  Member 3                Database                Make clinic calibration
                                                  wound-specific and
                                                  visits wound-linked

  Member 4                Frontend                Add wound selection,
                                                  fix first-vs-follow-up
                                                  clinic form, connect
                                                  real API data
  -----------------------------------------------------------------------

**Team rule for the final day:** agree on the `wound_id`, calibration
behavior, endpoint names, and response fields first. Then integrate. Do
not spend the day redesigning the UI or adding new features. Finish the
smallest complete workflow and test it end to end.
