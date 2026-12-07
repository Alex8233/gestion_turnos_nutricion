let turnosRegistrados = [];

let pacientesTurnos = [];

let profesionalesTurnos = [];

let tiposConsultaTurnos = [];

async function obtenerRegistrosTurnos(endpoint) {
  const registros = [];
  let skip = 0;
  const limite = 100;

  while (true) {
    const pagina = await apiRequest(`${endpoint}?skip=${skip}&limit=${limite}`);

    registros.push(...pagina);

    if (pagina.length < limite) {
      return registros;
    }

    skip += limite;
  }
}

async function cargarTurnos() {
  const contenedor = document.getElementById("section-turnos");

  contenedor.innerHTML = `
        <div class="module-header">

            <h2>Gestión de turnos</h2>

            <button id="nuevoTurno"
                    class="btn-primary"
                    disabled>
                + Nuevo turno
            </button>

        </div>

        <div class="filters">

            <input type="search"
                   id="buscarTurno"
                   class="search-input"
                   placeholder="Buscar paciente o fecha..."
                   aria-label="Buscar turno">

            <select id="filtroEstado"
                    aria-label="Filtrar por estado">

                <option value="">Todos los estados</option>
                <option value="Reservado">Reservados</option>
                <option value="Realizado">Realizados</option>
                <option value="Cancelado">Cancelados</option>
                <option value="Ausente">Ausentes</option>

            </select>

        </div>

        <div id="tablaTurnos"
             class="table-container">

            Cargando turnos...

        </div>
    `;

  const tabla = contenedor.querySelector("#tablaTurnos");

  try {
    const esAdmin = usuarioActual.role === "admin";

    const resultados = await Promise.all([
      obtenerRegistrosTurnos("/turnos"),

      obtenerRegistrosTurnos("/pacientes"),

      obtenerRegistrosTurnos("/tipos-consulta"),

      esAdmin ? obtenerRegistrosTurnos("/profesionales") : Promise.resolve([]),
    ]);

    if (!tabla.isConnected) {
      return;
    }

    turnosRegistrados = resultados[0];
    pacientesTurnos = resultados[1];
    tiposConsultaTurnos = resultados[2];
    profesionalesTurnos = resultados[3];

    renderizarTurnos(turnosRegistrados);

    const boton = document.getElementById("nuevoTurno");

    boton.disabled = false;

    boton.addEventListener("click", () => {
      abrirFormularioTurno();
    });

    document
      .getElementById("buscarTurno")
      .addEventListener("input", filtrarTurnos);

    document
      .getElementById("filtroEstado")
      .addEventListener("change", filtrarTurnos);
  } catch (error) {
    tabla.textContent = error.message;
  }
}

function nombrePacienteTurno(id) {
  const paciente = pacientesTurnos.find((p) => p.id_paciente === id);

  if (!paciente) {
    return `Paciente #${id}`;
  }

  return `${paciente.persona.nombre} ` + `${paciente.persona.apellido}`;
}

function nombreProfesionalTurno(id) {
  const profesional = profesionalesTurnos.find((p) => p.id_profesional === id);

  if (profesional) {
    return `${profesional.persona.nombre} ` + `${profesional.persona.apellido}`;
  }

  if (usuarioActual.id_profesional === id) {
    return "Profesional actual";
  }

  return `Profesional #${id}`;
}

function nombreConsultaTurno(id) {
  const consulta = tiposConsultaTurnos.find((c) => c.id_tipo_consulta === id);

  return consulta
    ? `${consulta.nombre} - ${consulta.modalidad}`
    : `Consulta #${id}`;
}

function filtrarTurnos() {
  const texto = document
    .getElementById("buscarTurno")
    .value.toLowerCase()
    .trim();

  const estado = document.getElementById("filtroEstado").value;

  const filtrados = turnosRegistrados.filter((turno) => {
    const datos = [
      nombrePacienteTurno(turno.id_paciente),
      turno.fecha,
      turno.hora,
      turno.id_turno,
    ]
      .join(" ")
      .toLowerCase();

    return datos.includes(texto) && (!estado || turno.estado === estado);
  });

  renderizarTurnos(filtrados);
}

function renderizarTurnos(turnos) {
  const contenedor = document.getElementById("tablaTurnos");

  contenedor.replaceChildren();

  if (turnos.length === 0) {
    contenedor.textContent = "No se encontraron turnos.";

    return;
  }

  const tabla = document.createElement("table");

  tabla.className = "data-table";

  const encabezado = tabla.createTHead().insertRow();

  const columnas = [
    "ID",
    "Fecha",
    "Hora",
    "Paciente",
    "Profesional",
    "Consulta",
    "Estado",
    "Acciones",
  ];

  columnas.forEach((columna) => {
    const th = document.createElement("th");

    th.textContent = columna;

    encabezado.appendChild(th);
  });

  const cuerpo = tabla.createTBody();

  turnos.forEach((turno) => {
    const fila = cuerpo.insertRow();

    const datos = [
      turno.id_turno,
      turno.fecha.split("-").reverse().join("/"),
      turno.hora.slice(0, 5),
      nombrePacienteTurno(turno.id_paciente),
      nombreProfesionalTurno(turno.id_profesional),
      nombreConsultaTurno(turno.id_tipo_consulta),
    ];

    datos.forEach((valor) => {
      fila.insertCell().textContent = valor;
    });

    const estado = document.createElement("span");

    estado.className = `estado-turno estado-${turno.estado.toLowerCase()}`;

    estado.textContent = turno.estado;

    fila.insertCell().appendChild(estado);

    const acciones = fila.insertCell();

    acciones.className = "table-actions";

    if (turno.estado === "Reservado") {
      agregarAccionTurno(acciones, "Reprogramar", () =>
        abrirFormularioTurno(turno),
      );

      agregarAccionTurno(acciones, "Realizado", () =>
        cambiarEstadoTurno(turno, "Realizado"),
      );

      agregarAccionTurno(acciones, "Ausente", () =>
        cambiarEstadoTurno(turno, "Ausente"),
      );

      agregarAccionTurno(acciones, "Cancelar", () =>
        cambiarEstadoTurno(turno, "Cancelado"),
      );
    }

    if (turno.estado === "Cancelado" || turno.estado === "Ausente") {
      agregarAccionTurno(acciones, "Eliminar", () => eliminarTurno(turno));
    }
  });

  contenedor.appendChild(tabla);
}

function agregarAccionTurno(contenedor, texto, accion) {
  const boton = document.createElement("button");

  boton.className = "btn-table";

  boton.textContent = texto;

  boton.addEventListener("click", async () => {
    boton.disabled = true;

    try {
      await accion();
    } finally {
      boton.disabled = false;
    }
  });

  contenedor.appendChild(boton);
}

function agregarOpcionTurno(select, valor, texto) {
  const opcion = document.createElement("option");

  opcion.value = valor;
  opcion.textContent = texto;

  select.appendChild(opcion);
}

function abrirFormularioTurno(turno = null) {
  if (!usuarioActual) {
    return;
  }

  const anterior = document.getElementById("turnoModal");

  if (anterior) {
    anterior.remove();
  }

  const modal = document.createElement("div");

  modal.id = "turnoModal";
  modal.className = "modal-overlay";

  modal.innerHTML = `
        <div class="modal-card"
             role="dialog"
             aria-modal="true"
             aria-labelledby="tituloTurno">

            <h2 id="tituloTurno">
                ${turno ? "Reprogramar turno" : "Nuevo turno"}
            </h2>

            <form id="turnoForm">

                <div class="form-grid">

                    <div class="form-group">
                        <label for="turnoPaciente">Paciente *</label>
                        <select id="turnoPaciente" required></select>
                    </div>

                    <div class="form-group">
                        <label for="turnoProfesional">
                            Profesional *
                        </label>
                        <select id="turnoProfesional" required></select>
                    </div>

                    <div class="form-group">
                        <label for="turnoConsulta">
                            Tipo de consulta *
                        </label>
                        <select id="turnoConsulta" required></select>
                    </div>

                    <div class="form-group">
                        <label for="turnoFecha">Fecha *</label>
                        <input id="turnoFecha"
                               type="date"
                               required>
                    </div>

                    <div class="form-group">
                        <label for="turnoHora">Hora *</label>
                        <input id="turnoHora"
                               type="time"
                               required>
                    </div>

                </div>

                <div id="turnoError"
                     class="error-message"
                     role="alert"
                     hidden></div>

                <div class="modal-actions">

                    <button type="button"
                            id="cerrarTurno"
                            class="btn-secondary">
                        Cerrar
                    </button>

                    <button type="submit"
                            id="guardarTurno"
                            class="btn-primary">
                        Guardar turno
                    </button>

                </div>

            </form>

        </div>
    `;

  document.body.appendChild(modal);

  const pacientes = document.getElementById("turnoPaciente");

  const profesionales = document.getElementById("turnoProfesional");

  const consultas = document.getElementById("turnoConsulta");

  agregarOpcionTurno(pacientes, "", "Seleccionar paciente");

  pacientesTurnos.forEach((paciente) => {
    agregarOpcionTurno(
      pacientes,
      paciente.id_paciente,
      nombrePacienteTurno(paciente.id_paciente),
    );
  });

  if (usuarioActual.role === "admin") {
    agregarOpcionTurno(profesionales, "", "Seleccionar profesional");

    profesionalesTurnos.forEach((profesional) => {
      agregarOpcionTurno(
        profesionales,
        profesional.id_profesional,
        nombreProfesionalTurno(profesional.id_profesional),
      );
    });
  } else {
    agregarOpcionTurno(
      profesionales,
      usuarioActual.id_profesional,
      "Profesional actual",
    );

    profesionales.disabled = true;
  }

  agregarOpcionTurno(consultas, "", "Seleccionar tipo de consulta");

  tiposConsultaTurnos.forEach((consulta) => {
    agregarOpcionTurno(
      consultas,
      consulta.id_tipo_consulta,
      nombreConsultaTurno(consulta.id_tipo_consulta),
    );
  });

  if (turno) {
    if (!pacientesTurnos.some((p) => p.id_paciente === turno.id_paciente)) {
      agregarOpcionTurno(
        pacientes,
        turno.id_paciente,
        `Paciente #${turno.id_paciente}`,
      );
    }

    pacientes.value = turno.id_paciente;
    pacientes.disabled = true;

    profesionales.value = turno.id_profesional;

    consultas.value = turno.id_tipo_consulta;

    document.getElementById("turnoFecha").value = turno.fecha;

    document.getElementById("turnoHora").value = turno.hora.slice(0, 5);
  }

  document
    .getElementById("cerrarTurno")
    .addEventListener("click", () => modal.remove());

  document
    .getElementById("turnoForm")
    .addEventListener("submit", async (event) => {
      event.preventDefault();

      await guardarTurno(turno, modal);
    });
}

async function guardarTurno(turno, modal) {
  const boton = document.getElementById("guardarTurno");

  const cerrar = document.getElementById("cerrarTurno");

  const mensaje = document.getElementById("turnoError");

  mensaje.hidden = true;

  boton.disabled = true;
  cerrar.disabled = true;

  boton.textContent = "Guardando...";

  const datos = {
    fecha: document.getElementById("turnoFecha").value,

    hora: document.getElementById("turnoHora").value,

    id_profesional: Number(document.getElementById("turnoProfesional").value),

    id_tipo_consulta: Number(document.getElementById("turnoConsulta").value),
  };

  try {
    if (turno) {
      await apiRequest(`/turnos/${turno.id_turno}`, "PATCH", datos);
    } else {
      datos.id_paciente = Number(
        document.getElementById("turnoPaciente").value,
      );

      await apiRequest("/turnos", "POST", datos);
    }

    modal.remove();

    await cargarTurnos();

    actualizarResumenTurnos();
  } catch (error) {
    mensaje.textContent = error.message;

    mensaje.hidden = false;
  } finally {
    boton.disabled = false;
    cerrar.disabled = false;

    boton.textContent = "Guardar turno";
  }
}

async function cambiarEstadoTurno(turno, estado) {
  const confirmar = window.confirm(
    `¿Cambiar el turno #${turno.id_turno} a ${estado}?`,
  );

  if (!confirmar) {
    return;
  }

  try {
    await apiRequest(`/turnos/${turno.id_turno}/estado`, "PATCH", {
      estado: estado,
    });

    await cargarTurnos();

    actualizarResumenTurnos();
  } catch (error) {
    window.alert(error.message);
  }
}

async function eliminarTurno(turno) {
  const confirmar = window.confirm(`¿Eliminar el turno #${turno.id_turno}?`);

  if (!confirmar) {
    return;
  }

  try {
    await apiRequest(`/turnos/${turno.id_turno}`, "DELETE");

    await cargarTurnos();

    actualizarResumenTurnos();
  } catch (error) {
    window.alert(error.message);
  }
}

function actualizarResumenTurnos() {
  cargarEstadisticas().catch((error) => {
    mostrarError(error.message);
  });
}
