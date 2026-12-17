const API_URL = "/api/tareas/";

function getCookie(name) {
  const match = document.cookie.match(new RegExp("(^| )" + name + "=([^;]+)"));
  return match ? decodeURIComponent(match[2]) : "";
}

function mostrarMensaje(texto, esError = false) {
  const box = document.getElementById("mensaje-api");
  if (!box) return;
  if (!texto) {
    box.innerHTML = "";
    return;
  }
  const claseAlerta = esError ? "alert alert-error" : "alert alert-success";
  box.innerHTML = `<div class="${claseAlerta}">${texto}</div>`;
}

function siguienteEstado(estadoActual) {
  if (estadoActual === "Pendiente") return "En proceso";
  if (estadoActual === "En proceso") return "Completada";
  return "Pendiente";
}

function obtenerFiltrosActuales() {
  const estado = document.getElementById("js-filtro-estado")?.value || "";
  const texto = document.getElementById("js-buscar")?.value.trim() || "";
  return { estado, texto };
}

async function cargarTareas(filtroEstado = "", filtroSprint = "") {
  const params = new URLSearchParams();
  if (filtroEstado) params.set("estado", filtroEstado);
  if (filtroSprint) params.set("sprint", filtroSprint);

  const url = `${API_URL}${params.toString() ? `?${params.toString()}` : ""}`;
  const resp = await fetch(url);
  if (!resp.ok) {
    mostrarMensaje("No se pudieron cargar las tareas desde la API.", true);
    return;
  }

  const data = await resp.json();
  const items = Array.isArray(data) ? data : (data.results || []);
  const tbody = document.getElementById("tabla-tareas-body");
  if (!tbody) return;
  tbody.innerHTML = "";

  if (!items.length) {
    tbody.innerHTML = `
      <tr>
        <td colspan="7" class="task-desc">No se encontraron tareas con ese filtro.</td>
      </tr>
    `;
    return;
  }

  items.forEach((tarea, index) => {
    const tr = document.createElement("tr");
    const proximo = siguienteEstado(tarea.estado);
    const etiquetaSprint =
      tarea.sprint ||
      (tarea.trimestres_info && tarea.trimestres_info.length
        ? tarea.trimestres_info.join(", ")
        : "-");
    const etiquetaGrupo = tarea.grupo_nombre ? ` · ${tarea.grupo_nombre}` : "";

    tr.innerHTML = `
      <td>${index + 1}</td>
      <td>${tarea.titulo}</td>
      <td>${etiquetaSprint}</td>
      <td>${tarea.departamento}${etiquetaGrupo}</td>
      <td>${tarea.fecha_limite}</td>
      <td><span class="badge">${tarea.estado}</span></td>
      <td class="actions-cell">
        <button type="button" class="btn btn-secondary btn-sm" onclick="cambiarEstado(${tarea.id}, '${proximo}')">Pasar a ${proximo}</button>
        <button type="button" class="btn btn-danger btn-sm" onclick="eliminarTarea(${tarea.id})">Eliminar</button>
      </td>
    `;
    tbody.appendChild(tr);
  });
}

async function cambiarEstado(id, nuevoEstado) {
  const { estado, texto } = obtenerFiltrosActuales();
  const resp = await fetch(`${API_URL}${id}/`, {
    method: "PATCH",
    headers: {
      "Content-Type": "application/json",
      "X-CSRFToken": getCookie("csrftoken"),
    },
    body: JSON.stringify({ estado: nuevoEstado }),
  });

  if (!resp.ok) {
    if (resp.status === 401 || resp.status === 403) {
      mostrarMensaje("Debes iniciar sesión para modificar registros.", true);
      return;
    }
    const err = await resp.json().catch(() => ({}));
    mostrarMensaje(JSON.stringify(err) || "Error al actualizar estado.", true);
    return;
  }

  mostrarMensaje("Estado actualizado vía PATCH.");
  cargarTareas(estado, texto);
}

async function eliminarTarea(id) {
  const { estado, texto } = obtenerFiltrosActuales();
  const resp = await fetch(`${API_URL}${id}/`, {
    method: "DELETE",
    headers: { "X-CSRFToken": getCookie("csrftoken") },
  });

  if (!resp.ok) {
    if (resp.status === 401 || resp.status === 403) {
      mostrarMensaje("Debes iniciar sesión para modificar registros.", true);
      return;
    }
    mostrarMensaje("Error al eliminar la tarea.", true);
    return;
  }

  mostrarMensaje("Tarea eliminada vía DELETE.");
  cargarTareas(estado, texto);
}

const formTareaApi = document.getElementById("form-tarea-api");
if (formTareaApi) {
  formTareaApi.addEventListener("submit", async (e) => {
    e.preventDefault();
    const { estado, texto } = obtenerFiltrosActuales();
    const payload = {
      titulo: document.getElementById("api_titulo").value,
      descripcion: document.getElementById("api_descripcion").value,
      sprint: document.getElementById("api_sprint").value,
      departamento: document.getElementById("api_departamento").value,
      fecha_limite: document.getElementById("api_fecha_limite").value,
      estado: document.getElementById("api_estado").value,
    };

    const resp = await fetch(API_URL, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": getCookie("csrftoken"),
      },
      body: JSON.stringify(payload),
    });

    if (!resp.ok) {
      if (resp.status === 401 || resp.status === 403) {
        mostrarMensaje("Debes iniciar sesión para modificar registros.", true);
        return;
      }
      const err = await resp.json().catch(() => ({}));
      mostrarMensaje(JSON.stringify(err) || "Error al crear tarea.", true);
      return;
    }

    e.target.reset();
    mostrarMensaje("Tarea creada vía API.");
    cargarTareas(estado, texto);
  });
}

function aplicarFiltrosFrontend() {
  const { estado, texto } = obtenerFiltrosActuales();
  cargarTareas(estado, texto);
}

document.addEventListener("DOMContentLoaded", () => {
  const inputBuscar = document.getElementById("js-buscar");
  const selectEstado = document.getElementById("js-filtro-estado");
  const btnCargar = document.getElementById("js-btn-cargar");
  const btnLimpiar = document.getElementById("js-btn-limpiar");

  let timer;
  inputBuscar?.addEventListener("input", () => {
    clearTimeout(timer);
    timer = setTimeout(aplicarFiltrosFrontend, 200);
  });

  selectEstado?.addEventListener("change", aplicarFiltrosFrontend);
  btnCargar?.addEventListener("click", aplicarFiltrosFrontend);

  btnLimpiar?.addEventListener("click", () => {
    if (inputBuscar) inputBuscar.value = "";
    if (selectEstado) selectEstado.value = "";
    cargarTareas("", "");
  });

  cargarTareas();
});