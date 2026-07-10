/**
 * NetPulse - login & registration form handling for login.html.
 */

document.addEventListener("DOMContentLoaded", () => {
  // If already authenticated, skip straight to the dashboard.
  if (NetPulseAPI.isAuthenticated()) {
    window.location.href = "dashboard.html";
    return;
  }

  const loginForm = document.getElementById("login-form");
  const registerForm = document.getElementById("register-form");
  const showRegisterLink = document.getElementById("show-register");
  const showLoginLink = document.getElementById("show-login");
  const loginPanel = document.getElementById("login-panel");
  const registerPanel = document.getElementById("register-panel");
  const loginError = document.getElementById("login-error");
  const registerError = document.getElementById("register-error");
  const registerSuccess = document.getElementById("register-success");

  function toggle(showRegister) {
    loginPanel.style.display = showRegister ? "none" : "block";
    registerPanel.style.display = showRegister ? "block" : "none";
    loginError.classList.remove("show");
    registerError.classList.remove("show");
  }

  showRegisterLink?.addEventListener("click", (e) => { e.preventDefault(); toggle(true); });
  showLoginLink?.addEventListener("click", (e) => { e.preventDefault(); toggle(false); });

  loginForm?.addEventListener("submit", async (e) => {
    e.preventDefault();
    loginError.classList.remove("show");
    const submitBtn = loginForm.querySelector("button[type=submit]");
    submitBtn.disabled = true;
    submitBtn.innerHTML = `<span class="spinner"></span> Signing in…`;

    try {
      const username = document.getElementById("login-username").value.trim();
      const password = document.getElementById("login-password").value;
      const token = await NetPulseAPI.login(username, password);
      NetPulseAPI.setToken(token.access_token);
      localStorage.setItem("netpulse_username", username);
      window.location.href = "dashboard.html";
    } catch (err) {
      loginError.textContent = err.message || "Login failed. Check your credentials.";
      loginError.classList.add("show");
      submitBtn.disabled = false;
      submitBtn.textContent = "Sign in";
    }
  });

  registerForm?.addEventListener("submit", async (e) => {
    e.preventDefault();
    registerError.classList.remove("show");
    registerSuccess.classList.remove("show");
    const submitBtn = registerForm.querySelector("button[type=submit]");
    submitBtn.disabled = true;
    submitBtn.innerHTML = `<span class="spinner"></span> Creating account…`;

    try {
      const username = document.getElementById("register-username").value.trim();
      const email = document.getElementById("register-email").value.trim();
      const password = document.getElementById("register-password").value;
      await NetPulseAPI.register(username, email, password);
      registerSuccess.textContent = "Account created. You can sign in now.";
      registerSuccess.classList.add("show");
      registerForm.reset();
      setTimeout(() => toggle(false), 1200);
    } catch (err) {
      registerError.textContent = err.message || "Registration failed.";
      registerError.classList.add("show");
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = "Create account";
    }
  });
});
