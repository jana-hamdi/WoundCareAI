
const patientId =
    new URLSearchParams(window.location.search).get('id');

let patientProgressChart = null;

async function loadPatientRecord() {
    const message = document.getElementById('recordMessage');

    if (!patientId) {
        message.textContent = 'Patient ID is missing.';
        return;
    }

    try {
        const data = await apiRequest(
            `/doctor/patients/${encodeURIComponent(patientId)}`
        );

        const patient = data.patient || {};
        const visits = data.visits || [];

        document.getElementById('patientName').textContent =
            patient.name || 'Patient';

        document.getElementById('patientId').textContent =
            patient.id || patientId;

        renderPatientStats(visits);
        renderLatestVisit(visits[0]);
        renderTimeline(visits);
        renderProgress(visits);

    } catch (error) {
        message.textContent =
            `Unable to load patient record: ${error.message}`;
    }
}


// Patient statistics
function renderPatientStats(visits) {
    const latest = visits[0];

    document.getElementById('recordVisitCount').textContent =
        visits.length;

    document.getElementById('recordLatestArea').textContent =
        formatArea(latest?.area_cm2);

    const baseline = visits[visits.length - 1]?.area_cm2;
    const current = latest?.area_cm2;

    let change = 'Not available';

    if (
        baseline !== null &&
        baseline !== undefined &&
        baseline > 0 &&
        current !== null &&
        current !== undefined
    ) {
        change =
            `${(((current - baseline) / baseline) * 100).toFixed(1)}%`;
    }

    document.getElementById('recordAreaChange').textContent = change;
}


// Latest visit images and metrics
function renderLatestVisit(visit) {
    if (!visit) return;

    const imageElements = {
        original: document.getElementById('originalImage'),
        mask: document.getElementById('maskImage'),
        overlay: document.getElementById('overlayImage')
    };

    Object.entries(imageElements).forEach(([type, element]) => {
        const url = getImageUrl(visit, type);

        if (url) {
            element.src = url;
            element.hidden = false;
        } else {
            element.removeAttribute('src');
            element.hidden = true;
        }
    });

    document.getElementById('recordPixelArea').textContent =
        visit.pixel_area ?? 'Not available';

    document.getElementById('recordArea').textContent =
        formatArea(visit.area_cm2);

    document.getElementById('recordCalibration').textContent =
        visit.calibration_method || '—';

    document.getElementById('recordCalibrationStatus').textContent =
        visit.calibration_status || '—';

    renderColors(visit.color_distribution || {});
}


// Descriptive color percentages
function renderColors(colors) {
    const values = [
        ['redPink', colors.red_pink],
        ['yellow', colors.yellow],
        ['dark', colors.dark],
        ['other', colors.other]
    ];

    values.forEach(([name, value]) => {
        const number = Number(value);

        const text = document.getElementById(`color-${name}`);
        const bar = document.getElementById(`bar-${name}`);

        if (value === null || value === undefined) {
            text.textContent = 'Not available';
            bar.style.width = '0%';
            return;
        }

        const percentage = Math.max(0, Math.min(100, number));

        text.textContent = `${number.toFixed(1)}%`;
        bar.style.width = `${percentage}%`;
    });
}


// Visit timeline
function renderTimeline(visits) {
    const timeline = document.getElementById('visitTimeline');

    timeline.replaceChildren();

    if (!visits.length) {
        timeline.textContent = 'No visits recorded yet.';
        return;
    }

    visits.forEach(visit => {
        const item = document.createElement('div');
        item.className = 'timeline-item';

        const title = document.createElement('b');

        title.textContent =
            getVisitKind(visit) === 'clinic'
                ? 'Clinic visit'
                : 'Home photo follow-up';

        const date = document.createElement('small');

        date.textContent =
            `${formatDate(visit.created_at)} · ${formatArea(visit.area_cm2)}`;

        const note = document.createElement('p');

        note.textContent =
            visit.doctor_notes || 'No clinical notes recorded.';

        item.append(title, date, note);
        timeline.appendChild(item);
    });
}


// Area chart: only calibrated visits with cm² values
function renderProgress(visits) {
    const canvas =
        document.getElementById('patientProgressChart');

    if (!canvas || !window.Chart) return;

    const validVisits = [...visits]
        .filter(visit => visit.area_cm2 != null)
        .reverse();

    if (patientProgressChart) {
        patientProgressChart.destroy();
    }

    patientProgressChart = new Chart(canvas, {
        type: 'line',

        data: {
            labels: validVisits.map(visit =>
                formatDate(visit.created_at)
            ),

            datasets: [{
                label: 'Estimated wound area (cm²)',

                data: validVisits.map(visit =>
                    Number(visit.area_cm2)
                ),

                borderColor: '#9b5f45',
                backgroundColor: 'rgba(155,95,69,.12)',
                fill: true,
                tension: .35,
                pointRadius: 4
            }]
        },

        options: {
            responsive: true,
            maintainAspectRatio: false,

            plugins: {
                legend: {
                    display: false
                }
            },

            scales: {
                y: {
                    title: {
                        display: true,
                        text: 'Area (cm²)'
                    }
                }
            }
        }
    });
}


// Save a clinic visit
document.getElementById('patientClinicForm')
    ?.addEventListener('submit', async event => {

        event.preventDefault();

        const message =
            document.getElementById('recordMessage');

        const length =
            Number(document.getElementById('recordLength').value);

        const width =
            Number(document.getElementById('recordWidth').value);

        if (length <= 0 || width <= 0) {
            message.textContent =
                'Enter valid length and width measurements.';
            return;
        }

        const payload = {
            patient_id: patientId,
            doctor_length_cm: length,
            doctor_width_cm: width,
            doctor_notes:
                document.getElementById('recordNotes').value,
            calibration_method: 'doctor'
        };

        message.textContent = 'Saving clinic visit...';

        try {
            await apiRequest('/visits/clinic', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify(payload)
            });

            message.textContent =
                'Clinic visit saved successfully.';

            event.target.reset();

            await loadPatientRecord();

        } catch (error) {
            message.textContent = error.message;
        }
    });

loadPatientRecord();
