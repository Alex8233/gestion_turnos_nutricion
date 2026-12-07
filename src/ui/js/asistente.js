function cargarAsistente() {
  const seccion = document.getElementById("section-asistente");

  seccion.innerHTML = `
        <div class="assistant-container">

            <div class="assistant-header">
                <h2>Asistente IA</h2>
                <p>
                    Consultá información estadística
                    y financiera de NutriGestión.
                </p>
            </div>

            <div class="assistant-warning">
                No ingreses nombres, DNI, correos
                ni información clínica de pacientes.
            </div>

            <div id="chatMensajes" class="chat-messages">
                <div class="chat-message bot">
                    Hola, soy el asistente de NutriGestión.
                    ¿Qué información necesitás consultar?
                </div>
            </div>

            <div class="chat-suggestions">

                <button type="button"
                    data-pregunta="¿Cuántos turnos realizados hubo este año?">
                    Turnos realizados
                </button>

                <button type="button"
                    data-pregunta="¿Cuánto dinero ingresó este mes?">
                    Ingresos del mes
                </button>

                <button type="button"
                    data-pregunta="¿Cuál es el saldo total pendiente?">
                    Saldo pendiente
                </button>

                <button type="button"
                    data-pregunta="¿Cuántos turnos fueron cancelados este año?">
                    Turnos cancelados
                </button>

            </div>

            <form id="chatForm" class="chat-form">

                <input
                    id="chatPregunta"
                    type="text"
                    placeholder="Escribí tu consulta..."
                    minlength="3"
                    maxlength="1000"
                    autocomplete="off"
                    required
                >

                <button
                    id="chatEnviar"
                    type="submit"
                    class="btn-primary">
                    Enviar
                </button>

            </form>

            <p class="chat-disclaimer">
                La IA puede cometer errores.
                Verificá los resultados en Informes.
                Cada consulta es independiente.
            </p>

        </div>
    `;

  const formulario = document.getElementById("chatForm");

  const input = document.getElementById("chatPregunta");

  formulario.addEventListener("submit", async (event) => {
    event.preventDefault();

    await enviarPreguntaAsistente();
  });

  seccion.querySelectorAll("[data-pregunta]").forEach((boton) => {
    boton.addEventListener("click", () => {
      input.value = boton.dataset.pregunta;

      input.focus();
    });
  });
}

function agregarMensajeAsistente(contenedor, mensaje, tipo) {
  const elemento = document.createElement("div");

  elemento.className = `chat-message ${tipo}`;

  elemento.textContent = mensaje;

  contenedor.appendChild(elemento);

  contenedor.scrollTop = contenedor.scrollHeight;

  return elemento;
}

async function enviarPreguntaAsistente() {
  const input = document.getElementById("chatPregunta");

  const boton = document.getElementById("chatEnviar");

  const mensajes = document.getElementById("chatMensajes");

  const pregunta = input.value.trim();

  if (pregunta.length < 3 || boton.disabled) {
    return;
  }

  agregarMensajeAsistente(mensajes, pregunta, "user");

  input.value = "";

  input.disabled = true;

  boton.disabled = true;

  boton.textContent = "Consultando...";

  const esperando = agregarMensajeAsistente(
    mensajes,
    "Consultando información...",
    "bot",
  );

  try {
    const resultado = await apiRequest("/asistente/consultar", "POST", {
      pregunta: pregunta,
    });

    esperando.textContent = resultado.respuesta;
  } catch (error) {
    esperando.textContent = "No se pudo realizar la consulta: " + error.message;

    esperando.classList.add("chat-error");
  } finally {
    input.disabled = false;

    boton.disabled = false;

    boton.textContent = "Enviar";

    mensajes.scrollTop = mensajes.scrollHeight;

    input.focus();
  }
}
