async function buscarPersonaPorDni(dni) {
  let skip = 0;
  const limite = 100;

  while (true) {
    const personas = await apiRequest(`/personas?skip=${skip}&limit=${limite}`);

    const persona = personas.find((registro) => registro.dni === dni);

    if (persona) {
      return persona;
    }

    if (personas.length < limite) {
      return null;
    }

    skip += limite;
  }
}

function abrirFormularioRegistro(tipo) {
  if (!usuarioActual || usuarioActual.role !== "admin") {
    return;
  }

  if (!["paciente", "profesional"].includes(tipo)) {
    return;
  }

  const anterior = document.getElementById("registroModal");

  if (anterior) {
    anterior.remove();
  }

  const modal = document.createElement("div");

  modal.id = "registroModal";
  modal.className = "modal-overlay";

  modal.innerHTML = `
        <div class="modal-card"
             role="dialog"
             aria-modal="true"
             aria-labelledby="registroTitulo">

            <h2 id="registroTitulo">Registrar ${tipo}</h2>

            <form id="registroForm">

                <div class="form-grid">

                    <div class="form-group">
                        <label for="regNombre">Nombre *</label>
                        <input id="regNombre"
                               maxlength="100"
                               required>
                    </div>

                    <div class="form-group">
                        <label for="regApellido">Apellido *</label>
                        <input id="regApellido"
                               maxlength="100"
                               required>
                    </div>

                    <div class="form-group">
                        <label for="regDni">DNI *</label>
                        <input id="regDni"
                               inputmode="numeric"
                               pattern="[0-9]{8}"
                               maxlength="8"
                               required>
                    </div>

                    <div class="form-group">
                        <label for="regFecha">
                            Fecha de nacimiento
                        </label>
                        <input id="regFecha" type="date">
                    </div>

                    <div class="form-group">
                        <label for="regTelefono">Teléfono</label>
                        <input id="regTelefono"
                               type="tel"
                               maxlength="30">
                    </div>

                    <div class="form-group">
                        <label for="regEmail">Correo electrónico</label>
                        <input id="regEmail" type="email">
                    </div>

                    ${
                      tipo === "profesional"
                        ? `
                        <div class="form-group">
                            <label for="regMatricula">
                                Matrícula *
                            </label>
                            <input id="regMatricula"
                                   maxlength="30"
                                   required>
                        </div>
                    `
                        : ""
                    }

                </div>

                <div id="registroError"
                     class="error-message"
                     role="alert"
                     hidden>
                </div>

                <div class="modal-actions">

                    <button type="button"
                            id="cancelarRegistro"
                            class="btn-secondary">
                        Cancelar
                    </button>

                    <button type="submit"
                            id="guardarRegistro"
                            class="btn-primary">
                        Registrar
                    </button>

                </div>

            </form>

        </div>
    `;

  document.body.appendChild(modal);

  document.getElementById("regNombre").focus();

  document.getElementById("cancelarRegistro").addEventListener("click", () => {
    modal.remove();
  });

  document
    .getElementById("registroForm")
    .addEventListener("submit", async (event) => {
      event.preventDefault();

      await registrarPersona(tipo, modal);
    });
}

async function registrarPersona(tipo, modal) {
  const boton = document.getElementById("guardarRegistro");
  const cancelar = document.getElementById("cancelarRegistro");
  const errorElemento = document.getElementById("registroError");

  errorElemento.hidden = true;

  boton.disabled = true;
  cancelar.disabled = true;
  boton.textContent = "Registrando...";

  let personaCreada = false;

  const datos = {
    nombre: document.getElementById("regNombre").value.trim(),

    apellido: document.getElementById("regApellido").value.trim(),

    dni: document.getElementById("regDni").value.trim(),

    fecha_nacimiento: document.getElementById("regFecha").value || null,

    telefono: document.getElementById("regTelefono").value.trim() || null,

    email: document.getElementById("regEmail").value.trim() || null,
  };

  try {
    if (!datos.nombre || !datos.apellido) {
      throw new Error("Completá el nombre y apellido");
    }

    const matricula =
      tipo === "profesional"
        ? document.getElementById("regMatricula").value.trim()
        : null;

    if (tipo === "profesional" && !matricula) {
      throw new Error("Completá la matrícula");
    }

    let persona = await buscarPersonaPorDni(datos.dni);

    if (persona) {
      const confirmar = window.confirm(
        `El DNI ya pertenece a ${persona.nombre} ` +
          `${persona.apellido}. ¿Deseás utilizar esta persona?`,
      );

      if (!confirmar) {
        return;
      }
    } else {
      persona = await apiRequest("/personas", "POST", datos);

      personaCreada = true;
    }

    if (tipo === "paciente") {
      await apiRequest("/pacientes", "POST", {
        id_persona: persona.id_persona,
      });
    } else {
      await apiRequest("/profesionales", "POST", {
        id_persona: persona.id_persona,
        matricula: matricula,
      });
    }

    modal.remove();

    window.alert("Registro realizado correctamente");

    if (tipo === "paciente") {
      await cargarPacientes();
    } else {
      await cargarProfesionales();
    }
  } catch (error) {
    errorElemento.textContent = personaCreada
      ? `La persona fue creada, pero no se pudo completar ` +
        `el registro. Podés reintentar con el mismo DNI. ` +
        error.message
      : error.message;

    errorElemento.hidden = false;
  } finally {
    boton.disabled = false;
    cancelar.disabled = false;
    boton.textContent = "Registrar";
  }
}
