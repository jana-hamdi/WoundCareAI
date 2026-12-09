let patientRecords = [
  {id:'WC-001', name:'Ahmed Mohamed', last_visit:'12 Dec 2026', latest_area_cm2:7.8, review_status:'Awaiting review'},
  {id:'WC-002', name:'Mariam Ali', last_visit:'10 Dec 2026', latest_area_cm2:4.6, review_status:'Up to date'},
  {id:'WC-003', name:'Omar Hassan', last_visit:'08 Dec 2026', latest_area_cm2:6.2, review_status:'Awaiting review'}
];
async function loadDoctorData() {
  try {
    const data = await apiRequest('/doctor/dashboard');
    patientRecords = data.patients || patientRecords;
    document.getElementById('patientCount').textContent = data.patient_count ?? patientRecords.length;
    document.getElementById('monthlyVisits').textContent = data.monthly_visits ?? '—';
    document.getElementById('pendingReviews').textContent = data.pending_reviews ?? '—';
  } catch (error) {
    document.getElementById('patientCount').textContent = patientRecords.length;
    document.getElementById('monthlyVisits').textContent = '—';
    document.getElementById('pendingReviews').textContent = '—';
  }
  renderPatients(patientRecords);
}
function renderPatients(records) {
  const body = document.getElementById('patientRows');
  if (!records.length) { body.innerHTML = '<tr><td colspan="5" class="table-empty">No patient records found.</td></tr>'; return; }
  body.innerHTML = records.map(patient => `<tr><td>${patient.name || 'Patient'}</td><td>${patient.last_visit || '—'}</td><td>${formatArea(patient.latest_area_cm2)}</td><td>${patient.review_status || 'Up to date'}</td><td><a class="text-link" href="doctor-patient.html?id=${encodeURIComponent(patient.id)}">Open patient <i data-lucide="arrow-up-right"></i></a></td></tr>`).join('');
  document.getElementById('clinicPatient').innerHTML = '<option value="">Select a patient</option>' + records.map(p => `<option value="${p.id}">${p.name || `Patient ${p.id}`}</option>`).join('');
  if (window.lucide) lucide.createIcons();
}
document.getElementById('patientSearch')?.addEventListener('input', event => {
  const term = event.target.value.toLowerCase();
  renderPatients(patientRecords.filter(p => (p.name || '').toLowerCase().includes(term) || String(p.id).toLowerCase().includes(term)));
});
document.getElementById('clinicForm')?.addEventListener('submit', async event => {
  event.preventDefault();
  const message = document.getElementById('clinicMessage');
  const payload = { patient_id:document.getElementById('clinicPatient').value, doctor_length_cm:Number(document.getElementById('woundLength').value), doctor_width_cm:Number(document.getElementById('woundWidth').value), doctor_notes:document.getElementById('doctorNotes').value, calibration_method:'doctor' };
  message.textContent = 'Saving visit…';
  try {
    await apiRequest('/visits/clinic', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload) });
    message.textContent = 'Visit saved.'; event.target.reset(); loadDoctorData();
  } catch (error) { message.textContent = `${error.message}.`; }
});
loadDoctorData();
