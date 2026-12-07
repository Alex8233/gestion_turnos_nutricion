let pacientesRegistrados = [];

async function cargarPacientes() {
  const contenedor = document.getElementById("section-pacientes");

  contenedor.replaceChildren();

  const titulo = document.createElement("h2");
  titulo.textContent = "Gestión de pacientes";

  const buscador = document.createElement("input");

  buscador.type = "search";
  buscador.id = "buscarPaciente";
  buscador.className = "search-input";
  buscador.placeholder = "Buscar por nombre, apellido o DNI...";
  buscador.setAttribute("aria-label", "Buscar pacientes");

  const tabla = document.createElement("div");

  tabla.id = "tablaPacientes";
  tabla.className = "table-container";

  const encabezadoModulo = document.createElement("div");

  encabezadoModulo.className = "module-header";

  encabezadoModulo.appendChild(titulo);

  if (usuarioActual.role === "admin") {
    const botonNuevo = document.createElement("button");

    botonNuevo.className = "btn-primary";
    botonNuevo.textContent = "+ Nuevo paciente";

    botonNuevo.addEventListener("click", () => {
      abrirFormularioRegistro("paciente");
    });

    encabezadoModulo.appendChild(botonNuevo);
  }

  contenedor.append(encabezadoModulo, buscador, tabla);

  tabla.textContent = "Cargando pacientes...";

  try {
    pacientesRegistrados = [];

    const limite = 100;
    let skip = 0;

    while (true) {
      const registros = await apiRequest(
        `/pacientes?skip=${skip}&limit=${limite}`,
      );

      pacientesRegistrados.push(...registros);

      if (registros.length < limite) {
        break;
      }

      skip += limite;
    }

    renderizarPacientes(pacientesRegistrados);

    buscador.addEventListener("input", function () {
      const texto = buscador.value.toLowerCase().trim();

      const filtrados = pacientesRegistrados.filter((paciente) => {
        const persona = paciente.persona;

        const datos = [persona.nombre, persona.apellido, persona.dni]
          .join(" ")
          .toLowerCase();

        return datos.includes(texto);
      });

      renderizarPacientes(filtrados);
    });
  } catch (error) {
    tabla.textContent = error.message;
  }
}

function renderizarPacientes(pacientes) {
  const contenedor = document.getElementById("tablaPacientes");

  contenedor.replaceChildren();

  if (pacientes.length === 0) {
    contenedor.textContent = "No se encontraron pacientes.";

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
    "Teléfono",
    "Correo electrónico",
    "Estado",
  ];

  columnas.forEach((columna) => {
    const th = document.createElement("th");

    th.textContent = columna;

    filaEncabezado.appendChild(th);
  });

  const cuerpo = tabla.createTBody();

  pacientes.forEach((paciente) => {
    const fila = cuerpo.insertRow();

    const persona = paciente.persona;

    const datos = [
      paciente.id_paciente,
      persona.nombre,
      persona.apellido,
      persona.dni,
      persona.telefono || "—",
      persona.email || "—",
      paciente.is_active ? "Activo" : "Inactivo",
    ];

    datos.forEach((valor) => {
      const celda = fila.insertCell();

      celda.textContent = valor;
    });
  });

  contenedor.appendChild(tabla);
}
