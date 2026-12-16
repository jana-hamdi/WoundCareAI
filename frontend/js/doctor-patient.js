
const queryPatientId =
    new URLSearchParams(location.search).get('id');

let progressChart = null;

async function loadPatientRecord() {
    const message = document.getElementById('recordMessage');

    if (!queryPatientId) {
        message.textContent = 'Patient ID is missing.';
        return;
    }

    try {
        const data = await apiRequest(
            `/doctor/patients/${encodeURIComponent(queryPatientId)}`
        );

        const patient = data.patient || {};
        const visits = data.visits || [];

        document.querySelector('.profile-summary h2').textContent =
            patient.name || 'Patient';

        document.querySelector('.profile-summary p').textContent =
            `Patient ID: ${patient.id || queryPatientId}`;

        updatePatientStats(patient, visits);
        renderPatientTimeline(visits);
        renderLatestVisit(visits[0]);
        renderProgressChart(visits);

    } catch (error) {
        message.textContent =
            `Unable to load patient record: ${error.message}`;
    }
}

function updatePatientStats(patient, visits) {
    const latest = visits[0];

    const cards = document.querySelectorAll(
        '.app-main > .stats-grid .stat-card'
    );

    if (cards.length >= 3) {
        cards[0].querySelector('strong').textContent = visits.length;

        cards[1].querySelector('strong').textContent =
            formatArea(latest?.area_cm2);

        const baseline = visits[visits.length - 1]?.area_cm2;
        const current = latest?.area_cm2;

        let change = 'Not available';

        if (baseline > 0 && current != null) {
            change =
                `${(((current - baseline) / baseline) * 100).toFixed(1)}%`;
        }

        cards[2].querySelector('strong').textContent = change;
    }
}

function renderPatientTimeline(visits) {
    const timeline = document.querySelector('.timeline');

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
            visit.capture_method === 'doctor_camera'
                ? 'Clinic visit'
                : 'Home photo follow-up';

        const date = document.createElement('small');
        date.textContent =
            `${formatDate(visit.created_at)} · ${formatArea(visit.area_cm2)}`;

        const note = document.createElement('p');
        note.textContent = visit.doctor_notes || 'No notes recorded.';

        item.append(title, date, note);
        timeline.appendChild(item);
    });
}

function renderLatestVisit(visit) {
    if (!visit) return;

    const images = document.querySelectorAll('.image-compare img');

    const urls = [
        visit.original_image_url,
        visit.mask_url,
        visit.overlay_url
    ];

    images.forEach((image, index) => {
        image.removeAttribute('src');

        if (urls[index]) {
            image.src = urls[index];
        }
    });

    const metrics = document.querySelectorAll(
        '.image-compare + .result-metrics .metric-chip b'
    );

    if (metrics.length >= 3) {
        metrics[0].textContent = visit.pixel_area ?? 'Not available';
        metrics[1].textContent = formatArea(visit.area_cm2);
        metrics[2].textContent = visit.calibration_method || '—';
    }
}

function renderProgressChart(visits) {
    const canvas = document.getElementById('patientProgressChart');

    if (!window.Chart || !canvas) return;

    const validVisits = [...visits]
        .filter(visit => visit.area_cm2 != null)
        .reverse();

    if (progressChart) {
        progressChart.destroy();
    }

    progressChart = new Chart(canvas, {
        type: 'line',

        data: {
            labels: validVisits.map(
                visit => formatDate(visit.created_at)
            ),

            datasets: [{
                label: 'Estimated wound area (cm²)',

                data: validVisits.map(
                    visit => Number(visit.area_cm2)
                ),

                borderColor: '#9b5f45',
                backgroundColor: 'rgba(155,95,69,0.12)',
                fill: true,
                tension: 0.35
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
                    beginAtZero: false,
                    title: {
                        display: true,
                        text: 'Area (cm²)'
                    }
                }
            }
        }
    });
}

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
                'Enter valid wound measurements.';
            return;
        }

        const payload = {
            patient_id: queryPatientId,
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

            message.textContent = 'Visit saved successfully.';

            event.target.reset();

            await loadPatientRecord();

        } catch (error) {
            message.textContent = error.message;
        }
    });

loadPatientRecord();
