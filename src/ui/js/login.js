const loginForm = document.getElementById("loginForm");

const loginButton = document.getElementById("loginButton");

const loginError = document.getElementById("loginError");

loginForm.addEventListener("submit", async function (event) {
  event.preventDefault();

  loginError.hidden = true;

  const email = document.getElementById("email").value.trim();

  const password = document.getElementById("password").value;

  loginButton.disabled = true;

  loginButton.textContent = "Ingresando...";

  try {
    const resultado = await apiRequest(
      "/auth/login",
      "POST",
      {
        email: email,
        password: password,
      },
      false,
    );

    if (!resultado.access_token) {
      throw new Error("No se recibió el token");
    }

    guardarToken(resultado.access_token);

    window.location.replace("/dashboard");
  } catch (error) {
    loginError.textContent = error.message;

    loginError.hidden = false;
  } finally {
    loginButton.disabled = false;

    loginButton.textContent = "Ingresar al sistema";
  }
});

loginButton.disabled = false;
