
let patientRecords = [];

const patientRows = document.getElementById('patientRows');

async function loadDoctorData() {
    patientRows.innerHTML =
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
        patientRows.innerHTML =
            `<tr><td colspan="5">${error.message}</td></tr>`;

        document.getElementById('patientCount').textContent = '—';
        document.getElementById('monthlyVisits').textContent = '—';
        document.getElementById('pendingReviews').textContent = '—';
    }
}

function renderPatients(records) {
    patientRows.replaceChildren();

    if (!records.length) {
        patientRows.innerHTML =
            '<tr><td colspan="5">No assigned patients found.</td></tr>';
    }

    records.forEach(patient => {
        const row = document.createElement('tr');

        const values = [
            patient.name || 'Patient',
            formatDate(patient.last_visit),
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

        patientRows.appendChild(row);
    });

    updatePatientSelect(records);
}

function updatePatientSelect(records) {
    const select = document.getElementById('clinicPatient');

    select.replaceChildren();

    const placeholder = document.createElement('option');
    placeholder.value = '';
    placeholder.textContent = 'Select a patient';

    select.appendChild(placeholder);

    records.forEach(patient => {
        const option = document.createElement('option');

        option.value = patient.id;
        option.textContent = patient.name || `Patient ${patient.id}`;

        select.appendChild(option);
    });
}


// Patient search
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


// Record clinic visit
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
                'Select a patient and enter valid measurements.';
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

            message.textContent =
                'Clinic visit saved successfully.';

            event.target.reset();

            await loadDoctorData();

        } catch (error) {
            message.textContent = error.message;
        }
    }
);

loadDoctorData();
