# WoundCare AI

**Low-cost AI-assisted wound documentation and follow-up platform**

WoundCare AI is a web application prototype intended to help patients document wounds at home and help doctors review wound history during follow-up visits. Its computer-vision pipeline estimates wound area, describes color distribution inside the segmented region, and creates visual outputs that can be stored with each visit.

> **Important medical limitation:** This is an educational prototype and a documentation/monitoring aid. It is not a diagnostic system. It does not diagnose infection, identify tissue types, recommend treatment, or replace clinical judgment. Its measurements and color categories are approximate and have not been clinically validated.

---

## 1. The problem

Wound follow-up depends on repeated documentation. Comparing photographs by eye can be difficult when images differ in scale, framing, lighting, angle, or camera distance. Patients may also need a convenient way to share home photographs with their clinician, while clinicians need an organized history of images, measurements, and notes.

WoundCare AI aims to support this workflow by:
- segmenting the wound region from an image;
- estimating physical area when a usable calibration reference is available;
- reporting descriptive color proportions within the segmented region;
- preserving each visit's image and measurements for later review;
- supporting both patient-submitted home photographs and doctor-documented clinic visits.

## 2. What is and is not novel

Wound imaging, wound measurement, and AI-assisted wound documentation already exist in commercial and research products. WoundCare AI does **not** claim to invent wound segmentation or to be the first wound-monitoring platform.

The project's intended contribution is its integrated, low-cost workflow:
1. A patient can submit a home photograph with an Egyptian one-pound coin as a scale reference.
2. A doctor can document a clinic visit and enter measured wound dimensions for an approximate calibration workflow.
3. Both workflows feed a common visit-history model, with the calibration method and status recorded for each visit.
4. The doctor can review images, overlays, area estimates, descriptive color proportions, and notes over time.

The coin is a convenient local reference, not a medical-grade calibration marker. The workflow is a prototype and needs controlled validation before any clinical use.

## 3. Current AI pipeline

The current integrated entry point is:

```python
from src.wound_analysis import analyze_wound_image

result = analyze_wound_image(
    "path/to/image.jpeg",
    calibration_method="coin"
)
```

Supported calibration modes:

| Mode | Parameters | Behavior |
|---|---|---|
| `coin` | no extra parameters | Calls Roboflow coin detection, estimates coin ellipse/scale, excludes the coin region from the predicted wound mask, and estimates area in cm². |
| `doctor` | `doctor_length_cm`, `doctor_width_cm` | Uses doctor-entered wound length and width with the predicted mask's bounding-box dimensions to produce an approximate cm² estimate. |
| `none` | no extra parameters | Returns pixel area only; `area_cm2` remains `None`. |

Example doctor mode:

```python
result = analyze_wound_image(
    "clinic_image.jpeg",
    calibration_method="doctor",
    doctor_length_cm=4.0,
    doctor_width_cm=2.0
)
```

Example without calibration:

```python
result = analyze_wound_image(
    "image.jpeg",
    calibration_method="none"
)
```

### Pipeline stages

1. **Wound segmentation:** PyTorch U-Net with a ResNet34 encoder predicts a binary wound mask.
2. **Coin detection:** Roboflow hosted inference detects a one-pound coin in the home photograph.
3. **Coin measurement:** OpenCV estimates an outer ellipse and pixels-per-centimeter scale.
4. **Coin exclusion:** The detected coin bounding region, with padding, is removed from the wound mask before area/color calculations.
5. **Area calculation:** The mask's nonzero pixel count is converted to cm² when a calibration scale is available.
6. **Color analysis:** HSV thresholds calculate descriptive red/pink, yellow, dark, and other pixel proportions inside the mask.
7. **Visual outputs:** The pipeline saves a binary mask and a red overlay.

### Current outputs

The integration currently returns keys similar to:

```python
{
    "pixel_area": 130838,
    "area_cm2": 8.37,
    "calibration_method": "coin",
    "calibration_status": "approximate",
    "coin_result": {...},
    "color_distribution": {...},
    "mask_path": "outputs/wound_mask.png",
    "overlay_path": "outputs/wound_overlay.png"
}
```

**Important implementation note:** the current integration writes fixed filenames under `outputs/`. Before multiple users or concurrent web requests are supported, change this to unique per-visit/per-request filenames. Otherwise, later requests may overwrite earlier outputs.

---

## 4. Work completed so far

### Dataset and model
- Obtained and inspected the CO2Wounds-V2 dataset.
- Checked image/mask pairing and used its official training and validation split.
- Implemented preprocessing to resize images/masks to 512×512.
- Implemented U-Net with ResNet34 ImageNet-pretrained encoder.
- Trained with BCE + Dice loss and AdamW.
- Best reported validation Dice: **0.8120**.
- Best reported validation IoU: **0.7119**.

These are preliminary results on the project's validation split, not clinical performance claims. The dataset concerns chronic wounds from leprosy patients in Colombia, so generalization to other wound types, skin tones, cameras, and environments is not established.

### Coin calibration
- Connected to the Roboflow coin model `coin-vwpuw/2`.
- Tested detection of the `1 pound` class.
- Implemented ellipse-based coin measurement.
- Debugged the contour selection so the outer coin boundary is selected rather than the inner decorative boundary.
- Current integration test on one local photograph returned coin confidence about 0.926, major axis about 316.3 px, minor axis about 308.82 px, and approximate scale about 125.01 px/cm.

The code has used `COIN_DIAMETER_CM = 2.5` as an assumption. **Verify the actual diameter of the exact coin denomination/issue being used before treating cm² output as physically meaningful.** The scale also assumes the coin and wound are approximately on the same plane and that perspective distortion is limited.

### Area and color analysis
- Implemented pixel-area calculation and optional cm² conversion.
- Implemented doctor-entered length/width calibration as an approximate prototype method.
- Implemented HSV-based descriptive color proportions.
- Tested synthetic color quadrants and visually inspected at least one real-image segmentation/overlay.

The color thresholds are heuristic, sensitive to lighting and camera white balance, and are not validated clinical tissue classification.

### Integration
- Implemented `src/wound_analysis.py` as the combined entry point.
- Verified Python syntax.
- Ran the coin-calibrated integration on `wound_with_coin.jpeg`.
- Visually inspected the mask, overlay, and coin ellipse for that test image and reported them as looking correct.

---

## 5. Repository structure (expected/currently known)

```text
WoundCareAI/
├── data/
│   ├── raw/
│   │   └── co2wounds_v2/
│   └── sample_coin.jpg
├── models/
│   └── best_model.pth
├── outputs/
├── src/
│   ├── dataset.py
│   ├── model.py
│   ├── train.py
│   ├── predict.py
│   ├── coin_measurement.py
│   ├── doctor_calibration.py
│   ├── analysis.py
│   ├── color_analysis.py
│   ├── wound_analysis.py
│   └── test_*.py
├── tests/
├── docs/
├── .env                 # local only; never commit
├── .env.example
├── .gitignore
└── requirements.txt
```

This is an indicative structure based on the work completed so far. Check the actual repository before assuming every listed file exists.

---

## 6. Setup

### Python environment

The project was developed using Python 3.12.15 on Windows PowerShell.

```powershell
cd D:\WoundCareAI
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### PyTorch / CUDA

The original development machine used an NVIDIA RTX 3050 Laptop GPU and CUDA-enabled PyTorch. PyTorch wheel availability depends on the installed Python version, CUDA runtime, and platform. If the generic requirements installation does not provide the intended CUDA build, install the matching PyTorch and torchvision versions using the official PyTorch installation selector, then verify:

```powershell
python -c "import torch; print(torch.__version__); print(torch.cuda.is_available()); print(torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU')"
```

The project can run on CPU, but training/inference may be slower.

### Roboflow API key

Create a local `.env` file in the repository root:

```env
ROBOFLOW_API_KEY=replace_with_your_own_key
```

Never commit `.env`, paste the key into source code, or send it in chat. The coin inference code sends the submitted image to Roboflow's hosted inference service. Use synthetic/non-identifiable images during development. Real patient images require explicit informed consent, privacy review, and approval of the data-processing arrangement.

### Model checkpoint and dataset

The current prediction code expects:

```text
models/best_model.pth
```

The training dataset is not included in this handoff. Obtain it from its official source and review its current license/redistribution terms before sharing it or trained weights. Do not assume that the dataset or checkpoint can be redistributed publicly.

---

## 7. Tests

Install test dependencies (included in `requirements.txt`) and run:

```powershell
python -m pytest -q
```

The handoff test suite in `tests/test_core_pipeline.py` covers:
- pixel-area and cm² calculations;
- doctor calibration on a synthetic mask;
- coin exclusion mask geometry;
- `none`, `doctor`, and `coin` pipeline branches using mocked model/cloud calls.

These are software/unit tests. They do **not** prove segmentation accuracy, coin measurement accuracy, clinical validity, or safe operation on patient data.

Existing manual scripts may also be available under `src/`, for example:

```powershell
python -m src.test_coin_measurement
python -m src.test_doctor_calibration
python -m src.test_color_analysis
python -m src.test_exclusion_mask
```

Run only scripts that exist in the checked-out repository.

---

## 8. What remains — exact implementation plan

### Phase A — AI handoff and hardening
1. Run the automated tests and fix failures.
2. Add a small set of non-identifiable test images with expected qualitative behavior (do not commit private patient photos).
3. Verify the actual one-pound coin diameter and update `COIN_DIAMETER_CM` only after measurement/source verification.
4. Test coin calibration under different lighting, angles, distances, coin positions, and coin/wound separation.
5. Reject or flag photos where the coin is partially hidden, too small, blurry, tilted, or overlaps the wound.
6. Make output paths unique per request/visit. Return generated paths rather than overwriting `outputs/wound_mask.png` and `outputs/wound_overlay.png`.
7. Load the U-Net once when the backend starts, rather than reloading weights on every image prediction.
8. Return structured errors (e.g. missing coin, low confidence, empty mask, unreadable image) that the web app can display safely.
9. Add image validation: file type, file size, dimensions, and empty-mask handling.
10. Document model/dataset licenses and external inference data flow.

### Phase B — Backend and database
Recommended stack: Flask + SQLite for the course prototype.

Suggested entities:
- **User:** id, name, email, password_hash, role (`patient` / `doctor`).
- **Wound:** id, patient_id, location/body_site, created_at, status/notes as appropriate.
- **Visit:** id, wound_id, created_at, capture_method, image_path, mask_path, overlay_path, pixel_area, area_cm2, calibration_method, calibration_status, color_distribution_json, doctor_notes.
- **DoctorPatient:** doctor_id, patient_id, relationship/permission status.

Important:
- Each visit has its own calibration method and results.
- Never apply a scale from one photograph to another photograph.
- A fixed clinic camera alone does not guarantee scale; camera distance, angle, and wound plane matter.
- Store password hashes, not plain-text passwords.
- Enforce authorization so a doctor can only view patients they are permitted to access.
- Validate uploads and use safe generated filenames.
- Keep secrets in environment variables.
- Add database migrations or a documented schema initialization process.

Suggested API contract between backend and AI:

**Request (internal Python call):**
```python
analyze_wound_image(
    image_path,
    calibration_method="coin"  # or "doctor" / "none"
)
```

**Response (conceptual JSON):**
```json
{
  "pixel_area": 130838,
  "area_cm2": 8.37,
  "calibration_method": "coin",
  "calibration_status": "approximate",
  "color_distribution": {
    "red_pink": {"pixels": 130397, "percentage": 99.66},
    "yellow": {"pixels": 0, "percentage": 0.0},
    "dark": {"pixels": 0, "percentage": 0.0},
    "other": {"pixels": 441, "percentage": 0.34}
  },
  "mask_path": "generated/mask.png",
  "overlay_path": "generated/overlay.png"
}
```

The backend should persist the returned values and paths against the newly created Visit record. Do not expose server filesystem paths directly to the browser; serve authorized image URLs instead.

### Phase C — Frontend
**Patient dashboard**
- Register/login.
- View own wounds and visit history.
- Upload a wound image.
- Explain how to place the coin near (not on/overlapping) the wound, on approximately the same plane.
- Show whether calibration succeeded and clearly label approximate measurements.
- Show previous visit records.

**Doctor dashboard**
- View only assigned/authorized patients.
- Open a wound's visit timeline.
- View original image, mask, and overlay.
- View area estimates, calibration method/status, and descriptive color percentages.
- Add visit notes and measurements.
- Compare visits with clear dates and measurement caveats.

### Phase D — Progress tracking and integration
1. Display area over time only when the measurements are comparable and calibration is valid enough for the intended demonstration.
2. If comparing two areas, a simple percentage change can be calculated as:

   `((previous_area - current_area) / previous_area) * 100`

   Label it as change in estimated area, not proof of healing.
3. Test patient and doctor permissions.
4. Test upload errors, missing coin, missing model, and failed cloud inference.
5. Test the complete flow from patient upload to doctor review.
6. Prepare demo data that contains no identifiable patient information.

---

## 9. Team division (3 people)

### Person 1 — AI / Computer Vision (current AI owner)
**Completed:** dataset preparation, U-Net training, prediction, coin detection, coin measurement, doctor calibration, area calculation, color analysis, integration.

**Remaining:**
- run/fix tests;
- verify coin diameter and calibration assumptions;
- test difficult images and failure cases;
- make output paths unique;
- optimize model loading for server use;
- document AI inputs/outputs, limitations, dependencies, and errors;
- hand the AI module to backend developer.

**Deliverable:** tested AI module with stable Python function and documented return schema.

### Person 2 — Backend / Database
**Tasks:**
- Flask project structure and configuration;
- authentication and role-based authorization;
- SQLite schema and database operations;
- patient/doctor relationship permissions;
- image upload validation and secure storage;
- call the AI module and store one Visit per submitted image;
- endpoints for dashboards, visit history, notes, and image retrieval;
- error handling and integration tests.

**Deliverable:** working Flask APIs and persistent database.

### Person 3 — Frontend / UX / Integration
**Tasks:**
- patient and doctor UI;
- upload and calibration instructions;
- results and image visualization;
- wound history/timeline and area chart;
- doctor notes/measurements forms;
- connect frontend to backend APIs;
- responsive layout and demo flow;
- user-facing warnings about approximate estimates and non-diagnostic status.

**Deliverable:** complete patient/doctor web interface connected to backend.

### Shared responsibilities
- Agree on API request/response format before parallel implementation.
- Use Git branches and pull requests.
- Do not commit `.env`, `.venv`, private images, raw patient data, or unlicensed datasets/checkpoints.
- Test the complete workflow together before the demo.
- Keep a short changelog of decisions and known limitations.

---

## 10. Git and handoff checklist

Before pushing:
- [ ] `.env` is ignored by Git.
- [ ] `.venv/`, `__pycache__/`, temporary outputs, and private uploads are ignored.
- [ ] No API keys or passwords exist in tracked files.
- [ ] Dataset and checkpoint redistribution permissions have been checked.
- [ ] `requirements.txt` is updated.
- [ ] `README.md` and `docs/` are included.
- [ ] Tests run and results are recorded.
- [ ] The team knows where the model checkpoint should be placed.
- [ ] The team knows that Roboflow inference is cloud-based.
- [ ] The team knows that measurements are approximate and not diagnostic.

Suggested first commit:

```powershell
git status
git add README.md requirements.txt .env.example .gitignore src tests docs
git commit -m "Document AI pipeline and add handoff tests"
git push
```

Add `models/best_model.pth` only if its license and size permit redistribution. Otherwise provide a secure team-approved transfer method and document where it belongs.

---

## 11. Known limitations and risks

- Validation Dice/IoU are from one dataset split and are not clinical validation.
- The training dataset's wound population and capture conditions may not represent the intended users.
- Coin diameter assumption must be verified for the exact coin used.
- Coin and wound should be close to the same plane; perspective and tilt affect scale.
- Doctor calibration currently uses doctor-entered wound length/width and the predicted mask bounding box; it is an approximate method and not independent external scale calibration.
- HSV color bins are simple heuristics and depend on lighting, camera, skin/wound appearance, and white balance.
- The segmentation model can include healthy skin or miss wound regions.
- Cloud coin inference transmits the uploaded image to an external service.
- Fixed output filenames must be replaced before concurrent web use.
- A doctor-facing website must enforce patient authorization and protect uploaded images.

## 12. Suggested demo story

1. Patient logs in and opens an existing wound record.
2. Patient uploads a test image with a one-pound coin beside the wound.
3. The application segments the wound, detects the coin, estimates area, and displays the overlay and descriptive color percentages.
4. The visit is saved with `calibration_method=coin` and `calibration_status=approximate`.
5. Doctor logs in, opens the authorized patient's wound history, reviews the latest visit and prior visits, and adds a note.
6. The doctor compares estimated area trends while seeing the calibration method and limitations.

**Do not use real patient images in the course demo unless consent, privacy, and data handling have been approved.**
