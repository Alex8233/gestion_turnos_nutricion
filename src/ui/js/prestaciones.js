function formatoImporte(valor) {
  return new Intl.NumberFormat("es-AR", {
    style: "currency",
    currency: "ARS",
  }).format(Number(valor));
}

function fechaHoraActual() {
  const partes = new Intl.DateTimeFormat("sv-SE", {
    timeZone: "America/Argentina/Buenos_Aires",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
    hourCycle: "h23",
  }).format(new Date());

  return partes.replace(" ", "T");
}

function crearTablaFinanciera(contenedor, columnas, registros) {
  contenedor.replaceChildren();

  if (registros.length === 0) {
    contenedor.textContent = "No hay registros.";

    return;
  }

  const tabla = document.createElement("table");

  tabla.className = "data-table";

  const encabezado = tabla.createTHead().insertRow();

  columnas.forEach((columna) => {
    const th = document.createElement("th");

    th.textContent = columna;

    encabezado.appendChild(th);
  });

  const cuerpo = tabla.createTBody();

  registros.forEach((registro) => {
    const fila = cuerpo.insertRow();

    registro.forEach((valor) => {
      fila.insertCell().textContent = valor;
    });
  });

  contenedor.appendChild(tabla);
}

async function cargarPrestaciones() {
  const contenedor = document.getElementById("section-prestaciones");

  contenedor.innerHTML = `
        <div class="module-header">

            <h2>Gestión de prestaciones</h2>

            <button id="nuevaPrestacion"
                    class="btn-primary"
                    disabled>
                + Nueva prestación
            </button>

        </div>

        <div class="stats-grid financial-summary">

            <article class="stat-card">
                <p>Prestaciones registradas</p>
                <h3 id="cantidadPrestaciones">—</h3>
            </article>

            <article class="stat-card">
                <p>Total facturado</p>
                <h3 id="totalFacturado">—</h3>
            </article>

            <article class="stat-card">
                <p>Saldo pendiente</p>
                <h3 id="totalPendiente">—</h3>
            </article>

        </div>

        <div id="tablaPrestaciones"
             class="table-container">

            Cargando prestaciones...

        </div>
    `;

  const tabla = contenedor.querySelector("#tablaPrestaciones");

  try {
    const [prestaciones, turnos, saldos] = await Promise.all([
      obtenerRegistrosTurnos("/prestaciones"),

      obtenerRegistrosTurnos("/turnos"),

      apiRequest("/reportes/prestaciones-con-saldo"),
    ]);

    if (!tabla.isConnected) {
      return;
    }

    const saldosPorPrestacion = new Map(
      saldos.map((registro) => [
        registro.id_prestacion,
        Number(registro.saldo),
      ]),
    );

    const totalFacturado =
      prestaciones.reduce(
        (total, p) => total + Math.round(Number(p.importe_cobrado) * 100),
        0,
      ) / 100;

    const totalPendiente =
      saldos.reduce(
        (total, p) => total + Math.round(Number(p.saldo) * 100),
        0,
      ) / 100;

    document.getElementById("cantidadPrestaciones").textContent =
      prestaciones.length;

    document.getElementById("totalFacturado").textContent =
      formatoImporte(totalFacturado);

    document.getElementById("totalPendiente").textContent =
      formatoImporte(totalPendiente);

    const registros = prestaciones.map((p) => [
      p.id_prestacion,

      p.id_turno,

      p.fecha_realizacion.replace("T", " ").slice(0, 16),

      formatoImporte(p.importe_cobrado),

      formatoImporte(saldosPorPrestacion.get(p.id_prestacion) ?? 0),

      p.observacion_administrativa || "—",
    ]);

    crearTablaFinanciera(
      tabla,
      [
        "ID",
        "Turno",
        "Fecha de realización",
        "Importe",
        "Saldo pendiente",
        "Observación",
      ],
      registros,
    );

    const turnosDisponibles = turnos.filter(
      (turno) =>
        turno.estado === "Realizado" &&
        !prestaciones.some((p) => p.id_turno === turno.id_turno),
    );

    const boton = document.getElementById("nuevaPrestacion");

    boton.disabled = false;

    boton.addEventListener("click", () => {
      abrirFormularioPrestacion(turnosDisponibles);
    });
  } catch (error) {
    tabla.textContent = error.message;
  }
}

function abrirFormularioPrestacion(turnos) {
  if (turnos.length === 0) {
    window.alert("No hay turnos realizados pendientes de prestación.");

    return;
  }

  const modal = document.createElement("div");

  modal.className = "modal-overlay";

  modal.innerHTML = `
        <div class="modal-card"
             role="dialog"
             aria-modal="true"
             aria-labelledby="tituloPrestacion">

            <h2 id="tituloPrestacion">Nueva prestación</h2>

            <form id="prestacionForm">

                <div class="form-group">

                    <label for="prestacionTurno">
                        Turno realizado *
                    </label>

                    <select id="prestacionTurno"
                            required></select>

                </div>

                <div class="form-group">

                    <label for="prestacionFecha">
                        Fecha de realización *
                    </label>

                    <input type="datetime-local"
                           id="prestacionFecha"
                           step="1"
                           required>

                </div>

                <div class="form-group">

                    <label for="prestacionImporte">
                        Importe cobrado *
                    </label>

                    <input type="number"
                           id="prestacionImporte"
                           min="0"
                           max="99999999.99"
                           step="0.01"
                           required>

                </div>

                <div class="form-group">

                    <label for="prestacionObservacion">
                        Observación administrativa
                    </label>

                    <textarea id="prestacionObservacion"
                              maxlength="255"
                              rows="3"></textarea>

                </div>

                <div id="prestacionError"
                     class="error-message"
                     role="alert"
                     hidden></div>

                <div class="modal-actions">

                    <button type="button"
                            id="cerrarPrestacion"
                            class="btn-secondary">
                        Cancelar
                    </button>

                    <button type="submit"
                            id="guardarPrestacion"
                            class="btn-primary">
                        Registrar prestación
                    </button>

                </div>

            </form>

        </div>
    `;

  document.body.appendChild(modal);

  const select = modal.querySelector("#prestacionTurno");

  agregarOpcionTurno(select, "", "Seleccionar turno");

  turnos.forEach((turno) => {
    agregarOpcionTurno(
      select,
      turno.id_turno,
      `Turno #${turno.id_turno} - ${turno.fecha} - ` +
        `${turno.hora.slice(0, 5)} - Paciente #${turno.id_paciente}`,
    );
  });

  modal.querySelector("#prestacionFecha").value = fechaHoraActual();

  const cerrar = modal.querySelector("#cerrarPrestacion");

  cerrar.addEventListener("click", () => modal.remove());

  modal
    .querySelector("#prestacionForm")
    .addEventListener("submit", async (event) => {
      event.preventDefault();

      const boton = modal.querySelector("#guardarPrestacion");

      const mensaje = modal.querySelector("#prestacionError");

      boton.disabled = true;
      cerrar.disabled = true;
      mensaje.hidden = true;

      const datos = {
        id_turno: Number(select.value),

        fecha_realizacion: modal.querySelector("#prestacionFecha").value,

        importe_cobrado: modal.querySelector("#prestacionImporte").value,

        observacion_administrativa:
          modal.querySelector("#prestacionObservacion").value.trim() || null,
      };

      try {
        await apiRequest("/prestaciones", "POST", datos);

        modal.remove();

        await cargarPrestaciones();

        actualizarResumenTurnos();
      } catch (error) {
        mensaje.textContent = error.message;

        mensaje.hidden = false;
      } finally {
        boton.disabled = false;
        cerrar.disabled = false;
      }
    });
}
