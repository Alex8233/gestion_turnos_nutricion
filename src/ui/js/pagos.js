async function cargarPagos() {
  const contenedor = document.getElementById("section-pagos");

  contenedor.innerHTML = `
        <div class="module-header">

            <h2>Gestión de pagos</h2>

            <button id="nuevoPago"
                    class="btn-primary"
                    disabled>
                + Registrar pago
            </button>

        </div>

        <div class="stats-grid financial-summary">

            <article class="stat-card">
                <p>Total cobrado</p>
                <h3 id="totalCobradoPagos">—</h3>
            </article>

            <article class="stat-card">
                <p>Pagos registrados</p>
                <h3 id="cantidadPagosRegistrados">—</h3>
            </article>

        </div>

        <div id="tablaPagos"
             class="table-container">

            Cargando pagos...

        </div>
    `;

  const tabla = contenedor.querySelector("#tablaPagos");

  try {
    const [pagos, saldos] = await Promise.all([
      obtenerRegistrosTurnos("/pagos"),

      apiRequest("/reportes/prestaciones-con-saldo"),
    ]);

    if (!tabla.isConnected) {
      return;
    }

    const totalCobrado =
      pagos.reduce(
        (total, pago) => total + Math.round(Number(pago.importe) * 100),
        0,
      ) / 100;

    document.getElementById("totalCobradoPagos").textContent =
      formatoImporte(totalCobrado);

    document.getElementById("cantidadPagosRegistrados").textContent =
      pagos.length;

    const registros = pagos.map((pago) => [
      pago.id_pago,

      pago.id_prestacion,

      pago.fecha_pago.replace("T", " ").slice(0, 16),

      formatoImporte(pago.importe),

      pago.medio_pago,
    ]);

    crearTablaFinanciera(
      tabla,
      ["ID", "Prestación", "Fecha de pago", "Importe", "Medio de pago"],
      registros,
    );

    const boton = document.getElementById("nuevoPago");

    boton.disabled = false;

    boton.addEventListener("click", () => {
      abrirFormularioPago(saldos);
    });
  } catch (error) {
    tabla.textContent = error.message;
  }
}

function abrirFormularioPago(prestaciones) {
  if (prestaciones.length === 0) {
    window.alert("No hay prestaciones con saldo pendiente.");

    return;
  }

  const modal = document.createElement("div");

  modal.className = "modal-overlay";

  modal.innerHTML = `
        <div class="modal-card"
             role="dialog"
             aria-modal="true"
             aria-labelledby="tituloPago">

            <h2 id="tituloPago">Registrar pago</h2>

            <form id="pagoForm">

                <div class="form-group">

                    <label for="pagoPrestacion">
                        Prestación *
                    </label>

                    <select id="pagoPrestacion"
                            required></select>

                </div>

                <div class="balance-box">

                    <p>Saldo pendiente</p>

                    <strong id="saldoPago">—</strong>

                </div>

                <div class="form-group">

                    <label for="pagoFecha">
                        Fecha de pago *
                    </label>

                    <input type="datetime-local"
                           id="pagoFecha"
                           step="1"
                           required>

                </div>

                <div class="form-group">

                    <label for="pagoImporte">
                        Importe a pagar *
                    </label>

                    <input type="number"
                           id="pagoImporte"
                           min="0.01"
                           max="99999999.99"
                           step="0.01"
                           required>

                </div>

                <div class="form-group">

                    <label for="pagoMedio">
                        Medio de pago *
                    </label>

                    <select id="pagoMedio" required>

                        <option value="">Seleccionar</option>
                        <option value="Efectivo">Efectivo</option>
                        <option value="Transferencia">Transferencia</option>
                        <option value="Debito">Débito</option>
                        <option value="Credito">Crédito</option>
                        <option value="Mercado Pago">Mercado Pago</option>
                        <option value="Otro">Otro</option>

                    </select>

                </div>

                <div id="pagoError"
                     class="error-message"
                     role="alert"
                     hidden></div>

                <div class="modal-actions">

                    <button type="button"
                            id="cerrarPago"
                            class="btn-secondary">
                        Cancelar
                    </button>

                    <button type="submit"
                            id="guardarPago"
                            class="btn-primary"
                            disabled>
                        Registrar pago
                    </button>

                </div>

            </form>

        </div>
    `;

  document.body.appendChild(modal);

  const select = modal.querySelector("#pagoPrestacion");

  const importe = modal.querySelector("#pagoImporte");

  const saldoElemento = modal.querySelector("#saldoPago");

  const boton = modal.querySelector("#guardarPago");

  const mensaje = modal.querySelector("#pagoError");

  const cerrar = modal.querySelector("#cerrarPago");

  agregarOpcionTurno(select, "", "Seleccionar prestación");

  prestaciones.forEach((prestacion) => {
    agregarOpcionTurno(
      select,
      prestacion.id_prestacion,
      `Prestación #${prestacion.id_prestacion} - ` +
        `Saldo: ${formatoImporte(prestacion.saldo)}`,
    );
  });

  modal.querySelector("#pagoFecha").value = fechaHoraActual();

  let solicitudSaldo = 0;

  select.addEventListener("change", async () => {
    const solicitud = ++solicitudSaldo;

    const id = select.value;

    mensaje.hidden = true;

    importe.value = "";

    boton.disabled = true;

    saldoElemento.textContent = "—";

    if (!id) {
      return;
    }

    try {
      const resultado = await apiRequest(`/pagos/prestacion/${id}/saldo`);

      if (solicitud !== solicitudSaldo || !modal.isConnected) {
        return;
      }

      const saldo = Number(resultado.saldo);

      saldoElemento.textContent = formatoImporte(saldo);

      importe.max = saldo.toFixed(2);

      boton.disabled = saldo <= 0;
    } catch (error) {
      if (solicitud !== solicitudSaldo) {
        return;
      }

      mensaje.textContent = error.message;

      mensaje.hidden = false;
    }
  });

  cerrar.addEventListener("click", () => modal.remove());

  modal.querySelector("#pagoForm").addEventListener("submit", async (event) => {
    event.preventDefault();

    boton.disabled = true;
    cerrar.disabled = true;
    select.disabled = true;
    mensaje.hidden = true;

    const datos = {
      id_prestacion: Number(select.value),

      fecha_pago: modal.querySelector("#pagoFecha").value,

      importe: importe.value,

      medio_pago: modal.querySelector("#pagoMedio").value,
    };

    try {
      await apiRequest("/pagos", "POST", datos);

      modal.remove();

      await cargarPagos();

      actualizarResumenTurnos();
    } catch (error) {
      mensaje.textContent = error.message;

      mensaje.hidden = false;
    } finally {
      boton.disabled = false;
      cerrar.disabled = false;
      select.disabled = false;
    }
  });
}
