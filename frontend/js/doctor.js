
let patientRecords = [];

async function loadDoctorData() {
    const body = document.getElementById('patientRows');

    body.innerHTML =
        '<tr><td colspan="5">Loading patients...</td></tr>';

    try {
        const data = await apiRequest('/doctor/dashboard');

        patientRecords = data.patients || [];

        document.getElementById('patientCount').textContent =
            data.patient_count ?? patientRecords.length;

        document.getElementById('monthlyVisits').textContent =
            data.monthly_visits ?? '—';

        document.getElementById('pendingReviews').textContent =
            data.pending_reviews ?? '—';

        renderPatients(patientRecords);

    } catch (error) {
        body.innerHTML =
            `<tr><td colspan="5">${error.message}</td></tr>`;

        document.getElementById('patientCount').textContent = '—';
        document.getElementById('monthlyVisits').textContent = '—';
        document.getElementById('pendingReviews').textContent = '—';
    }
}

function renderPatients(records) {
    const body = document.getElementById('patientRows');

    body.replaceChildren();

    if (!records.length) {
        body.innerHTML =
            '<tr><td colspan="5">No assigned patients found.</td></tr>';
        return;
    }

    records.forEach(patient => {
        const row = document.createElement('tr');

        const values = [
            patient.name || 'Patient',
            patient.last_visit
                ? formatDate(patient.last_visit)
                : '—',
            formatArea(patient.latest_area_cm2),
            patient.review_status || 'Up to date'
        ];

        values.forEach(value => {
            const cell = document.createElement('td');
            cell.textContent = value;
            row.appendChild(cell);
        });

        const actionCell = document.createElement('td');
        const link = document.createElement('a');

        link.className = 'text-link';
        link.textContent = 'Open patient';

        link.href =
            `doctor-patient.html?id=${encodeURIComponent(patient.id)}`;

        actionCell.appendChild(link);
        row.appendChild(actionCell);

        body.appendChild(row);
    });

    const select = document.getElementById('clinicPatient');

    select.replaceChildren();

    const defaultOption = document.createElement('option');
    defaultOption.value = '';
    defaultOption.textContent = 'Select a patient';

    select.appendChild(defaultOption);

    patientRecords.forEach(patient => {
        const option = document.createElement('option');

        option.value = patient.id;
        option.textContent = patient.name;

        select.appendChild(option);
    });
}

document.getElementById('patientSearch')?.addEventListener(
    'input',
    event => {
        const term = event.target.value.toLowerCase();

        const filtered = patientRecords.filter(patient =>
            (patient.name || '').toLowerCase().includes(term) ||
            String(patient.id).toLowerCase().includes(term)
        );

        renderPatients(filtered);
    }
);

document.getElementById('clinicForm')?.addEventListener(
    'submit',
    async event => {
        event.preventDefault();

        const message = document.getElementById('clinicMessage');

        const patientId =
            document.getElementById('clinicPatient').value;

        const length =
            Number(document.getElementById('woundLength').value);

        const width =
            Number(document.getElementById('woundWidth').value);

        if (!patientId || length <= 0 || width <= 0) {
            message.textContent =
                'Please select a patient and enter valid measurements.';
            return;
        }

        const payload = {
            patient_id: patientId,
            doctor_length_cm: length,
            doctor_width_cm: width,
            doctor_notes:
                document.getElementById('doctorNotes').value,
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

            message.textContent = 'Clinic visit saved successfully.';

            event.target.reset();

            await loadDoctorData();

        } catch (error) {
            message.textContent = error.message;
        }
    }
);

loadDoctorData();
