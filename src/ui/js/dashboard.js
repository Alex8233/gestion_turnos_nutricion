let usuarioActual = null;

const titulos = {
  inicio: "Panel principal",
  pacientes: "Pacientes",
  profesionales: "Profesionales",
  turnos: "Turnos",
  prestaciones: "Prestaciones",
  pagos: "Pagos",
  informes: "Informes",
  asistente: "Asistente IA",
};

function mostrarError(mensaje) {
  const elemento = document.getElementById("dashboardError");

  elemento.textContent = mensaje;
  elemento.hidden = false;
}

async function cargarUsuario() {
  usuarioActual = await apiRequest("/auth/me");

  document.getElementById("userEmail").textContent = usuarioActual.email;

  document.getElementById("userRole").textContent =
    usuarioActual.role === "admin" ? "Administrador" : "Profesional";

  document.querySelectorAll("[data-admin]").forEach((elemento) => {
    elemento.hidden = usuarioActual.role !== "admin";
  });
}

async function cargarEstadisticas() {
  const anio = new Date().getFullYear();

  const desde = `${anio}-01-01`;
  const hasta = `${anio}-12-31`;

  const parametros = new URLSearchParams({
    desde: desde,
    hasta: hasta,
  });

  document.getElementById("reportPeriod").textContent =
    `Resumen de actividad — ${anio}`;

  const [turnos, ingresos] = await Promise.all([
    apiRequest(`/reportes/turnos-por-estado?${parametros}`),

    apiRequest(`/reportes/ingresos?${parametros}`),
  ]);

  const estados = {
    Reservado: 0,
    Realizado: 0,
    Cancelado: 0,
    Ausente: 0,
  };

  turnos.forEach((turno) => {
    estados[turno.estado] = turno.cantidad;
  });

  document.getElementById("totalReservados").textContent = estados.Reservado;

  document.getElementById("totalRealizados").textContent = estados.Realizado;

  document.getElementById("totalCancelados").textContent = estados.Cancelado;

  document.getElementById("totalAusentes").textContent = estados.Ausente;

  document.getElementById("totalPagos").textContent = ingresos.cantidad_pagos;

  const formatoMoneda = new Intl.NumberFormat("es-AR", {
    style: "currency",
    currency: "ARS",
  });

  document.getElementById("totalIngresos").textContent = formatoMoneda.format(
    Number(ingresos.total_ingresos),
  );
}

function mostrarSeccion(nombre) {
  if (!usuarioActual) {
    return;
  }

  if (nombre === "profesionales" && usuarioActual.role !== "admin") {
    return;
  }

  document.querySelectorAll(".dashboard-content section").forEach((seccion) => {
    seccion.hidden = true;
  });

  document.getElementById(`section-${nombre}`).hidden = false;

  document.getElementById("pageTitle").textContent = titulos[nombre];

  document.querySelectorAll(".sidebar-menu button").forEach((boton) => {
    boton.classList.toggle("active", boton.dataset.section === nombre);
  });

  if (nombre === "pacientes") {
    cargarPacientes();
  }

  if (nombre === "profesionales") {
    cargarProfesionales();
  }

  if (nombre === "turnos") {
    cargarTurnos();
  }

  if (nombre === "prestaciones") {
    cargarPrestaciones();
  }

  if (nombre === "pagos") {
    cargarPagos();
  }

  if (nombre === "informes") {
    cargarInformes();
  }
  if (nombre === "asistente") {
    cargarAsistente();
  }
}

document.querySelectorAll(".sidebar-menu button").forEach((boton) => {
  boton.addEventListener("click", function () {
    mostrarSeccion(boton.dataset.section);
  });
});

document.getElementById("logoutButton").addEventListener("click", cerrarSesion);

async function iniciarDashboard() {
  if (!obtenerToken()) {
    cerrarSesion();
    return;
  }

  try {
    await cargarUsuario();
  } catch (error) {
    cerrarSesion();
    return;
  }

  document.getElementById("dashboardContent").hidden = false;

  try {
    await cargarEstadisticas();
  } catch (error) {
    mostrarError(error.message);
  }
}

iniciarDashboard();
