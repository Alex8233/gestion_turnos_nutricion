function crearGraficoBarras(contenedor, registros) {
  contenedor.replaceChildren();

  if (registros.length === 0) {
    contenedor.textContent = "No hay registros para el período seleccionado.";

    return;
  }

  const maximo = Math.max(1, ...registros.map((r) => r.cantidad));

  registros.forEach((registro) => {
    const fila = document.createElement("div");

    fila.className = "chart-row";

    const etiqueta = document.createElement("span");

    etiqueta.className = "chart-label";

    etiqueta.textContent = registro.nombre;

    const fondo = document.createElement("div");

    fondo.className = "chart-track";

    const barra = document.createElement("div");

    barra.className = "chart-bar";

    barra.style.width = `${(registro.cantidad / maximo) * 100}%`;

    barra.style.backgroundColor = registro.color || "#478875";

    fondo.appendChild(barra);

    const cantidad = document.createElement("strong");

    cantidad.className = "chart-value";

    cantidad.textContent = registro.cantidad;

    fila.append(etiqueta, fondo, cantidad);

    contenedor.appendChild(fila);
  });
}

async function cargarInformes() {
  const contenedor = document.getElementById("section-informes");

  const anio = new Date().getFullYear();

  contenedor.innerHTML = `
        <div class="module-header">
            <h2>Informes y estadísticas</h2>
        </div>

        <form id="informesForm" class="report-filters">

            <div class="form-group">
                <label for="informeDesde">Desde</label>
                <input type="date"
                       id="informeDesde"
                       value="${anio}-01-01"
                       required>
            </div>

            <div class="form-group">
                <label for="informeHasta">Hasta</label>
                <input type="date"
                       id="informeHasta"
                       value="${anio}-12-31"
                       required>
            </div>

            <button type="submit"
                    id="generarInformes"
                    class="btn-primary">
                Generar informes
            </button>

        </form>

        <div id="informeError"
             class="error-message"
             role="alert"
             hidden></div>

        <div id="resultadosInformes" hidden>

            <div class="stats-grid financial-summary">

                <article class="stat-card">
                    <p>Total de turnos</p>
                    <h3 id="informeTotalTurnos">—</h3>
                </article>

                <article class="stat-card">
                    <p>Ingresos del período</p>
                    <h3 id="informeIngresos">—</h3>
                </article>

                <article class="stat-card">
                    <p>Cantidad de pagos</p>
                    <h3 id="informeCantidadPagos">—</h3>
                </article>

            </div>

            <div class="reports-grid">

                <article class="report-card">
                    <h3>Turnos por estado</h3>
                    <div id="graficoEstados"></div>
                </article>

                <article class="report-card">
                    <h3>Turnos por modalidad</h3>
                    <div id="graficoModalidades"></div>
                </article>

            </div>

            <article class="report-card">

                <h3>Turnos por profesional</h3>

                <div id="graficoProfesionales"></div>

            </article>

            <article class="report-card">

                <h3>Prestaciones con saldo pendiente</h3>

                <p class="report-description">
                    Saldos históricos sin filtro de fechas.
                </p>

                <div class="balance-box">
                    <p>Total pendiente de cobro</p>
                    <strong id="informeSaldoTotal">—</strong>
                </div>

                <div id="tablaSaldos"
                     class="table-container"></div>

            </article>

        </div>
    `;

  contenedor
    .querySelector("#informesForm")
    .addEventListener("submit", async (event) => {
      event.preventDefault();

      await generarInformes();
    });

  await generarInformes();
}

async function generarInformes() {
  const desde = document.getElementById("informeDesde").value;

  const hasta = document.getElementById("informeHasta").value;

  const boton = document.getElementById("generarInformes");

  const mensaje = document.getElementById("informeError");

  const resultados = document.getElementById("resultadosInformes");

  mensaje.hidden = true;

  resultados.hidden = true;

  if (!desde || !hasta || desde > hasta) {
    mensaje.textContent = "Seleccioná un período de fechas válido.";

    mensaje.hidden = false;

    return;
  }

  boton.disabled = true;

  boton.textContent = "Generando...";

  const parametros = new URLSearchParams({
    desde: desde,
    hasta: hasta,
  });

  try {
    const [estados, profesionales, modalidades, ingresos, saldos] =
      await Promise.all([
        apiRequest(`/reportes/turnos-por-estado?${parametros}`),

        apiRequest(`/reportes/turnos-por-profesional?${parametros}`),

        apiRequest(`/reportes/turnos-por-modalidad?${parametros}`),

        apiRequest(`/reportes/ingresos?${parametros}`),

        apiRequest("/reportes/prestaciones-con-saldo"),
      ]);

    if (!resultados.isConnected) {
      return;
    }

    const totalTurnos = estados.reduce(
      (total, registro) => total + registro.cantidad,
      0,
    );

    document.getElementById("informeTotalTurnos").textContent = totalTurnos;

    document.getElementById("informeIngresos").textContent = formatoImporte(
      ingresos.total_ingresos,
    );

    document.getElementById("informeCantidadPagos").textContent =
      ingresos.cantidad_pagos;

    const coloresEstados = {
      Reservado: "#d9b66e",

      Realizado: "#478875",

      Cancelado: "#c98383",

      Ausente: "#9ca3af",
    };

    crearGraficoBarras(
      document.getElementById("graficoEstados"),

      estados.map((registro) => ({
        nombre: registro.estado,

        cantidad: registro.cantidad,

        color: coloresEstados[registro.estado],
      })),
    );

    crearGraficoBarras(
      document.getElementById("graficoModalidades"),

      modalidades.map((registro) => ({
        nombre: registro.modalidad,

        cantidad: registro.cantidad,

        color: registro.modalidad === "Virtual" ? "#a9cbb6" : "#245b48",
      })),
    );

    crearGraficoBarras(
      document.getElementById("graficoProfesionales"),

      profesionales.map((registro) => ({
        nombre: `${registro.nombre} ${registro.apellido}`,

        cantidad: registro.cantidad,
      })),
    );

    const saldoTotal =
      saldos.reduce(
        (total, registro) => total + Math.round(Number(registro.saldo) * 100),

        0,
      ) / 100;

    document.getElementById("informeSaldoTotal").textContent =
      formatoImporte(saldoTotal);

    crearTablaFinanciera(
      document.getElementById("tablaSaldos"),

      [
        "Prestación",
        "Turno",
        "Importe cobrado",
        "Total pagado",
        "Saldo pendiente",
      ],

      saldos.map((registro) => [
        registro.id_prestacion,

        registro.id_turno,

        formatoImporte(registro.importe_cobrado),

        formatoImporte(registro.total_pagado),

        formatoImporte(registro.saldo),
      ]),
    );

    resultados.hidden = false;
  } catch (error) {
    mensaje.textContent = error.message;

    mensaje.hidden = false;
  } finally {
    boton.disabled = false;

    boton.textContent = "Generar informes";
  }
}
