// FRONTEND PREVIEW MODE — temporary until the Flask authentication API is ready.
// Set DEMO_MODE to false when Member 2 provides the real /auth/login endpoint.
const DEMO_MODE = true;

const loginForm = document.getElementById('loginForm');
const loginMessage = document.getElementById('loginMessage');
document.getElementById('togglePassword')?.addEventListener('click', () => {
  const field = document.getElementById('password');
  field.type = field.type === 'password' ? 'text' : 'password';
});

loginForm?.addEventListener('submit', async event => {
  event.preventDefault();
  const payload = Object.fromEntries(new FormData(loginForm).entries());
  if (DEMO_MODE) {
    loginMessage.textContent = 'Preview mode: opening the selected dashboard…';
    window.location.href = payload.role === 'doctor' ? 'doctor.html' : 'patient.html';
    return;
  }
  loginMessage.textContent = 'Signing in…';
  try {
    const result = await apiRequest('/auth/login', {
      method: 'POST',
      headers: {'Content-Type':'application/json'},
      body: JSON.stringify(payload)
    });
    const role = result.user?.role || payload.role;
    window.location.href = role === 'doctor' ? 'doctor.html' : 'patient.html';
  } catch (error) {
    loginMessage.textContent = error.message;
  }
});
