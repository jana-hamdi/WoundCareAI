
const DEMO_MODE = false;

const loginForm = document.getElementById('loginForm');
const loginMessage = document.getElementById('loginMessage');

document.getElementById('togglePassword')?.addEventListener('click', () => {
    const field = document.getElementById('password');

    field.type = field.type === 'password' ? 'text' : 'password';
});

loginForm?.addEventListener('submit', async event => {
    event.preventDefault();

    const payload = Object.fromEntries(
        new FormData(loginForm).entries()
    );

    loginMessage.textContent = 'Signing in...';

    try {
        const result = await apiRequest('/auth/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        });

        const role = result.user?.role;

        if (role === 'doctor') {
            window.location.href = 'doctor.html';
        } else if (role === 'patient') {
            window.location.href = 'patient.html';
        } else {
            throw new Error('Invalid user role returned by server.');
        }

    } catch (error) {
        loginMessage.textContent = error.message;
    }
});
