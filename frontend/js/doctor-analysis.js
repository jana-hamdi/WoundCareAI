
const patientId =
    new URLSearchParams(window.location.search).get('id');

let areaChart = null;
let colorChart = null;

async function loadWoundAnalysis() {
    try {
        if (!patientId) {
            throw new Error('Patient ID is missing.');
        }

        const data = await apiRequest(
            `/doctor/patients/${encodeURIComponent(patientId)}`
        );

        const patient = data.patient || {};
        const visits = data.visits || [];

        document.getElementById('analysisPatientName').textContent =
            patient.name || 'Patient';

        document.getElementById('analysisPatientId').textContent =
            patient.id || patientId;

        renderAnalysisCharts(visits);
        renderAnalysisImages(visits[0]);
        renderAnalysisHistory(visits);
        renderAnalysisStats(visits);

    } catch (error) {
        document.getElementById('analysisMessage').textContent =
            error.message;
    }
}


function renderAnalysisStats(visits) {
    const latest = visits[0];
    const baseline = visits[visits.length - 1];

    document.getElementById('analysisLatestArea').textContent =
        formatArea(latest?.area_cm2);

    document.getElementById('analysisBaselineArea').textContent =
        formatArea(baseline?.area_cm2);

    const redPink = latest?.color_distribution?.red_pink;

    document.getElementById('analysisRedPink').textContent =
        redPink == null ? '—' : `${Number(redPink).toFixed(1)}%`;

    document.getElementById('analysisCalibration').textContent =
        latest?.calibration_method || '—';
}


function renderAnalysisCharts(visits) {
    const chronological = [...visits].reverse();

    const areaVisits = chronological.filter(
        visit => visit.area_cm2 != null
    );

    const labels = areaVisits.map(
        visit => formatDate(visit.created_at)
    );

    if (areaChart) areaChart.destroy();

    areaChart = new Chart(
        document.getElementById('areaTrendChart'),
        {
            type: 'line',

            data: {
                labels,

                datasets: [{
                    label: 'Estimated area (cm²)',

                    data: areaVisits.map(
                        visit => Number(visit.area_cm2)
                    ),

                    borderColor: '#9b5f45',
                    backgroundColor: 'rgba(155,95,69,.12)',
                    fill: true,
                    tension: .35,
                    pointRadius: 5
                }]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                plugins: {
                    legend: { display: false }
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
        }
    );

    const colorVisits = chronological.filter(
        visit => visit.color_distribution
    );

    if (colorChart) colorChart.destroy();

    colorChart = new Chart(
        document.getElementById('colorTrendChart'),
        {
            type: 'line',

            data: {
                labels: colorVisits.map(
                    visit => formatDate(visit.created_at)
                ),

                datasets: [
                    {
                        label: 'Red / pink',
                        data: colorVisits.map(v =>
                            v.color_distribution.red_pink ?? null
                        ),
                        borderColor: '#9b5f45',
                        tension: .35
                    },
                    {
                        label: 'Yellow',
                        data: colorVisits.map(v =>
                            v.color_distribution.yellow ?? null
                        ),
                        borderColor: '#c8a85d',
                        tension: .35
                    },
                    {
                        label: 'Dark',
                        data: colorVisits.map(v =>
                            v.color_distribution.dark ?? null
                        ),
                        borderColor: '#62594d',
                        tension: .35
                    },
                    {
                        label: 'Other',
                        data: colorVisits.map(v =>
                            v.color_distribution.other ?? null
                        ),
                        borderColor: '#b9afa2',
                        tension: .35
                    }
                ]
            },

            options: {
                responsive: true,
                maintainAspectRatio: false,

                interaction: {
                    mode: 'index',
                    intersect: false
                },

                scales: {
                    y: {
                        min: 0,
                        max: 100,
                        title: {
                            display: true,
                            text: 'Color proportion (%)'
                        }
                    }
                }
            }
        }
    );
}


function renderAnalysisImages(visit) {
    const images = {
        analysisOriginal: 'original',
        analysisMask: 'mask',
        analysisOverlay: 'overlay'
    };

    if (!visit) return;

    Object.entries(images).forEach(([id, type]) => {
        const element = document.getElementById(id);
        const url = getImageUrl(visit, type);

        if (url) {
            element.src = url;
            element.hidden = false;
        } else {
            element.removeAttribute('src');
            element.hidden = true;
        }
    });

    document.getElementById('analysisPixelArea').textContent =
        visit.pixel_area ?? '—';

    document.getElementById('analysisArea').textContent =
        formatArea(visit.area_cm2);

    document.getElementById('analysisMethod').textContent =
        visit.calibration_method || '—';
}


function renderAnalysisHistory(visits) {
    const body = document.getElementById('analysisVisitRows');

    body.replaceChildren();

    if (!visits.length) {
        body.innerHTML =
            '<tr><td colspan="7">No visits recorded.</td></tr>';
        return;
    }

    visits.forEach(visit => {
        const row = document.createElement('tr');
        const colors = visit.color_distribution || {};

        const values = [
            formatDate(visit.created_at),
            formatArea(visit.area_cm2),
            colors.red_pink == null ? '—' : `${colors.red_pink}%`,
            colors.yellow == null ? '—' : `${colors.yellow}%`,
            colors.dark == null ? '—' : `${colors.dark}%`,
            visit.calibration_method || '—',
            getVisitKind(visit) === 'clinic' ? 'Clinic' : 'Home photo'
        ];

        values.forEach(value => {
            const cell = document.createElement('td');
            cell.textContent = value;
            row.appendChild(cell);
        });

        body.appendChild(row);
    });
}


loadWoundAnalysis();
