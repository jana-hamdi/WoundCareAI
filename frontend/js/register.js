document.getElementById('registerForm')?.addEventListener('submit', async event => {
  event.preventDefault();
  const message = document.getElementById('registerMessage');
  const password = document.getElementById('registerPassword').value;
  const confirm = document.getElementById('confirmPassword').value;
  if (password !== confirm) { message.textContent = 'The passwords do not match.'; return; }
  const payload = { name:document.getElementById('fullName').value.trim(), email:document.getElementById('registerEmail').value.trim(), role:document.getElementById('registerRole').value, password };
  try {
    await apiRequest('/auth/register', { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(payload) });
    message.textContent = 'Account created. You can now sign in.';
    setTimeout(() => location.href='login.html', 900);
  } catch (error) {
    message.textContent = `${error.message}. Registration will work after the backend endpoint is connected.`;
  }
});
