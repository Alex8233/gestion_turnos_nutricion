async function cargarProfesionales() {
  if (!usuarioActual || usuarioActual.role !== "admin") {
    return;
  }

  const contenedor = document.getElementById("section-profesionales");

  contenedor.replaceChildren();

  const titulo = document.createElement("h2");

  titulo.textContent = "Gestión de profesionales";

  const tablaContenedor = document.createElement("div");

  tablaContenedor.className = "table-container";

  const encabezadoModulo = document.createElement("div");

  encabezadoModulo.className = "module-header";

  const botonNuevo = document.createElement("button");

  botonNuevo.className = "btn-primary";
  botonNuevo.textContent = "+ Nuevo profesional";

  botonNuevo.addEventListener("click", () => {
    abrirFormularioRegistro("profesional");
  });

  encabezadoModulo.append(titulo, botonNuevo);

  contenedor.append(encabezadoModulo, tablaContenedor);

  tablaContenedor.textContent = "Cargando profesionales...";

  try {
    const profesionales = [];
    let skip = 0;
    const limite = 100;

    while (true) {
      const registros = await apiRequest(
        `/profesionales?skip=${skip}&limit=${limite}`,
      );

      profesionales.push(...registros);

      if (registros.length < limite) {
        break;
      }

      skip += limite;
    }

    tablaContenedor.replaceChildren();

    if (profesionales.length === 0) {
      tablaContenedor.textContent = "No hay profesionales registrados.";

      return;
    }

    const tabla = document.createElement("table");

    tabla.className = "data-table";

    const encabezado = tabla.createTHead();

    const filaEncabezado = encabezado.insertRow();

    const columnas = [
      "ID",
      "Nombre",
      "Apellido",
      "DNI",
      "Matrícula",
      "Correo electrónico",
      "Estado",
    ];

    columnas.forEach((columna) => {
      const th = document.createElement("th");

      th.textContent = columna;

      filaEncabezado.appendChild(th);
    });

    const cuerpo = tabla.createTBody();

    profesionales.forEach((profesional) => {
      const fila = cuerpo.insertRow();

      const persona = profesional.persona;

      const datos = [
        profesional.id_profesional,
        persona.nombre,
        persona.apellido,
        persona.dni,
        profesional.matricula,
        persona.email || "—",
        profesional.is_active ? "Activo" : "Inactivo",
      ];

      datos.forEach((valor) => {
        const celda = fila.insertCell();

        celda.textContent = valor;
      });
    });

    tablaContenedor.appendChild(tabla);
  } catch (error) {
    tablaContenedor.textContent = error.message;
  }
}
