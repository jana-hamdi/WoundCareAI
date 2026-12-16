# WoundCare AI — Frontend starter

A responsive HTML/CSS/JavaScript frontend using the approved warm clinical palette:
- Olive `#5C573E`
- Warm ivory `#E7E1D8`
- Terracotta `#9B5F45`
- Taupe `#CDBFB0`
- Dark brown `#524832`
- Soft white `#F7F4EF`

Typography: Cormorant Garamond for headings and Manrope for interface text. Icons: Lucide outline icons; the WoundCare AI brand mark uses a bandage icon. No emoji are used.

## Files
- `index.html`: public landing page
- `login.html`: sign-in page (registration UI placeholder)
- `patient.html`: patient workspace, image upload, analysis result area, visit-history placeholders
- `doctor.html`: doctor workspace, patient directory, clinic measurement form
- `css/style.css`: responsive styling
- `js/api.js`: shared API helper and API base URL
- `js/auth.js`, `js/patient.js`, `js/doctor.js`: page interactions

## Run locally
Open the folder in VS Code. Use the Live Server extension and open `index.html`.

The frontend is designed to call a Flask API at `http://127.0.0.1:5000/api`. Update `API_BASE` in `js/api.js` if the backend uses another address.

## API endpoints currently assumed by the frontend
These are integration placeholders and must be agreed with Member 2:
- `POST /auth/login` — JSON `{email, password, role}`
- `POST /visits/analyze` — multipart form with `image` and `calibration_method=coin`
- `GET /doctor/dashboard` — doctor summary and patient list
- `POST /visits/clinic` — JSON with `patient_id`, `doctor_length_cm`, `doctor_width_cm`, `doctor_notes`, `calibration_method`

The analysis display accepts either URL fields (`original_image_url`, `mask_url`, `overlay_url`) or the corresponding path fields. The backend should return browser-accessible URLs, not raw server filesystem paths.

## Important
Login is currently in temporary preview mode: any email/password opens the selected Patient or Doctor dashboard so the pages can be reviewed before the backend exists. This is NOT real authentication. In `js/auth.js`, set `DEMO_MODE` to `false` when the Flask authentication endpoint is ready. Visit history and analysis data remain illustrative until the backend is connected. This is a frontend integration starter, not a validated clinical product. Measurements and color analysis are estimates and must not be presented as a diagnosis.

## Additional completed UI pages
- `register.html`: registration form with role selection and client-side validation.
- `patient-history.html`: visit-history page with home/clinic filtering.
- `doctor-patient.html`: patient record detail, image comparison layout, color distribution, progress chart, and clinic visit form.
- Chart.js is used for the illustrative progress charts.

## Current implementation status
The pages, navigation, form validation, image preview, visit-history filtering, patient search, chart layouts, and page interactions are implemented. API calls remain integration placeholders until the Flask routes and authentication/session contract are finalized. The sample chart values and sample patient record are clearly marked as illustrative demo content; they are not real patient data. Image tiles in the doctor record are layout placeholders and must be replaced by the API-returned original/mask/overlay URLs.

## Pages
- `index.html` — landing page
- `login.html` — sign in
- `register.html` — create account
- `patient.html` — patient dashboard and photo upload
- `patient-history.html` — visit history and filtering
- `doctor.html` — doctor dashboard and patient directory
- `doctor-patient.html` — individual patient record and clinic visit entry


## Doctor navigation

Doctor flow: Dashboard → select a patient → Patient record → Wound analysis. The doctor profile is available from the profile link in the dashboard header and sidebar. The patient list uses sample records when the dashboard API is unavailable; replace these with API data during backend integration.
