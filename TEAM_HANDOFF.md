# Team handoff — next steps

## Team member 1: AI / Computer Vision
**Current owner has implemented:** dataset preparation, U-Net training/prediction, Roboflow coin detection, OpenCV coin ellipse measurement, coin exclusion, doctor-entered calibration, pixel/cm² area calculation, HSV color distribution, and `src/wound_analysis.py`.

**Next tasks:**
1. Run `python -m pytest -q` and fix any import/logic failures.
2. Confirm `COIN_DIAMETER_CM` against the exact one-pound coin being used.
3. Test coin placement, blur, lighting, angle, partial occlusion, and coin/wound overlap.
4. Make all generated filenames unique per request/visit.
5. Load the U-Net once at server startup; do not load checkpoint for every upload.
6. Document structured error cases and the AI response schema.
7. Explain to backend developer that Roboflow coin inference is cloud-hosted and sends the submitted image to that service.

**Handoff deliverable:** stable callable function, tests, model checkpoint transfer instructions, dependency list, and limitations.

## Team member 2: Backend / Database
**Tasks:**
1. Create Flask application factory/configuration.
2. Implement registration/login and secure password hashing.
3. Implement patient/doctor roles and doctor-patient authorization.
4. Create SQLite models: User, Wound, Visit, DoctorPatient.
5. Add validated image upload and safe unique storage paths.
6. Call AI function after upload and persist one Visit per image.
7. Add APIs for wound list, visit history, visit detail, doctor notes, and authorized image retrieval.
8. Handle errors such as no coin, low detection confidence, empty mask, model unavailable, and Roboflow/network failure.
9. Never expose raw local filesystem paths to the browser.

**Handoff deliverable:** documented APIs, database schema, and backend tests.

## Team member 3: Frontend / UX / Integration
**Tasks:**
1. Build patient dashboard and upload flow.
2. Show coin-placement instructions (coin beside wound, not overlapping, approximately same plane).
3. Show processing status and readable error messages.
4. Display original image, binary mask, and overlay.
5. Display pixel area, approximate cm² area, calibration method/status, and descriptive color percentages.
6. Build doctor dashboard and authorized patient list.
7. Build wound visit timeline, notes, and area trend visualization.
8. Clearly label results as estimates and avoid diagnostic language.
9. Integrate with backend APIs and test responsive behavior.

**Handoff deliverable:** patient and doctor UI connected to backend.

## Shared API contract

Backend invokes AI internally:

```python
result = analyze_wound_image(
    image_path,
    calibration_method="coin"  # "doctor" or "none"
)
```

For doctor calibration, pass `doctor_length_cm` and `doctor_width_cm`.

Backend should store the returned result on a new Visit record. A visit's calibration belongs to that photograph; never reuse a calibration scale from another image.

## Suggested database fields

### User
- id
- name
- email
- password_hash
- role

### Wound
- id
- patient_id
- body_site
- created_at

### Visit
- id
- wound_id
- created_at
- capture_method (`patient_upload` / `doctor_camera`)
- original_image_path
- mask_path
- overlay_path
- pixel_area
- area_cm2 (nullable)
- calibration_method
- calibration_status
- color_distribution_json
- doctor_notes

### DoctorPatient
- doctor_id
- patient_id
- permission/status fields

## Integration order

1. AI owner publishes function signature and sample response.
2. Backend owner builds upload endpoint and stores one Visit per upload.
3. Frontend owner builds screens against agreed API response examples.
4. Connect frontend to backend.
5. Run end-to-end patient upload → AI result → saved visit → doctor review.
6. Test authorization and failure cases.
