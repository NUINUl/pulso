let mode = "login"; // "login" | "register"

const submit = document.getElementById("submit");
const errorBox = document.getElementById("error");
const password = document.getElementById("password");

const TEXT = {
  login: { heading: "Log in", sub: "Welcome back.", submit: "Log in", switchText: "No account yet?", switchBtn: "Create one" },
  register: { heading: "Create account", sub: "Free plan: 5 monitors, checked every 5 minutes.", submit: "Create account",
    switchText: "Already have an account?", switchBtn: "Log in" },
};

function setMode(newMode) {
  mode = newMode;
  const t = TEXT[mode];
  document.getElementById("heading").textContent = t.heading;
  document.getElementById("subheading").textContent = t.sub;
  submit.textContent = t.submit;
  document.getElementById("switch-text").textContent = t.switchText;
  document.getElementById("switch").textContent = t.switchBtn;
  password.autocomplete = mode === "login" ? "current-password" : "new-password";
  errorBox.textContent = "";
}

document.getElementById("switch").addEventListener("click", () => setMode(mode === "login" ? "register" : "login"));

document.getElementById("auth-form").addEventListener("submit", async (event) => {
  event.preventDefault();
  errorBox.textContent = "";
  submit.disabled = true;
  try {
    await api(`/auth/${mode}`, {
      method: "POST",
      body: { email: document.getElementById("email").value, password: password.value },
    });
    window.location.href = "/dashboard";
  } catch (err) {
    errorBox.textContent = err.message;
  } finally {
    submit.disabled = false;
  }
});

// Already logged in? Go straight to the dashboard.
api("/auth/me").then(() => (window.location.href = "/dashboard")).catch(() => {});
