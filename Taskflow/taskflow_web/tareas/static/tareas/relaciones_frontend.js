const API_GRUPOS = "/api/grupos/";
const API_TRIMESTRES = "/api/trimestres/";
const API_TAREAS = "/api/tareas/";

let listaGrupos = [];
let listaTrimestres = [];
let listaTareas = [];
let tareasAsignadasIds = new Set();

function getCookie(name) {
  const value = `; ${document.cookie}`;
  const parts = value.split(`; ${name}=`);
  if (parts.length === 2) return parts.pop().split(";").shift();
  return "";
}

function mostrarMensajeRel(texto, esError = false) {
  const box = document.getElementById("mensaje-rel");
  if (!box) return;
  box.className = esError ? "alert alert-error" : "alert alert-success";
  box.textContent = texto;
}

function etiquetaTarea(t) {
  const sprintTxt = t.sprint ? ` | ${t.sprint}` : "";
  const grupoTxt = t.grupo_nombre ? ` (${t.grupo_nombre})` : " (Sin grupo)";
  return `#${t.id} ${t.titulo} [${t.estado}]${sprintTxt}${grupoTxt}`;
}

function renderDualSelect() {
  const grupoFiltro = document.getElementById("filtro-grupo-m2m").value;
  const qDisp = document.getElementById("buscar-disponibles").value.trim().toLowerCase();
  const qAsig = document.getElementById("buscar-asignados").value.trim().toLowerCase();

  const selDisp = document.getElementById("select-disponibles");
  const selAsig = document.getElementById("select-asignados");
  selDisp.innerHTML = "";
  selAsig.innerHTML = "";

  listaTareas.forEach((t) => {
    const label = etiquetaTarea(t);
    const opt = new Option(label, t.id);

    if (tareasAsignadasIds.has(t.id)) {
      if (!qAsig || label.toLowerCase().includes(qAsig)) {
        selAsig.add(opt);
      }
    } else {
      const coincideGrupo = !grupoFiltro || String(t.grupo || "") === grupoFiltro;
      if (coincideGrupo && (!qDisp || label.toLowerCase().includes(qDisp))) {
        selDisp.add(opt);
      }
    }
  });
}

function cargarTareasDelTrimestre() {
  const triId = Number(document.getElementById("sel-trimestre-m2m").value);
  const tri = listaTrimestres.find((item) => item.id === triId);
  tareasAsignadasIds = new Set(tri && Array.isArray(tri.tareas) ? tri.tareas : []);
  renderDualSelect();
}

function renderResumenes() {
  const boxGrupos = document.getElementById("resumen-grupos");
  if (boxGrupos) {
    boxGrupos.innerHTML =
      listaGrupos
        .map((g) => {
          const miembros = listaTareas.filter((t) => t.grupo === g.id);
          const titulos = miembros.map((t) => `#${t.id} ${t.titulo}`).join(", ") || "Sin tareas";
          return `<p><strong>${g.nombre}</strong> (${g.jornada}) — ${miembros.length}: ${titulos}</p>`;
        })
        .join("") || "<p><em>Sin grupos</em></p>";
  }

  const boxTri = document.getElementById("resumen-trimestres");
  if (boxTri) {
    boxTri.innerHTML =
      listaTrimestres
        .map((tr) => {
          const ids = new Set(tr.tareas || []);
          const asignadas = listaTareas.filter((t) => ids.has(t.id));
          const titulos = asignadas.map((t) => `#${t.id} ${t.titulo}`).join(", ") || "Sin tareas";
          return `<p><strong>${tr.nombre}</strong> (${tr.estado}) — ${asignadas.length}: ${titulos}</p>`;
        })
        .join("") || "<p><em>Sin trimestres</em></p>";
  }
}

async function cargarTodo() {
  const [rGrupos, rTri, rTareas] = await Promise.all([
    fetch(API_GRUPOS),
    fetch(API_TRIMESTRES),
    fetch(API_TAREAS),
  ]);

  listaGrupos = await rGrupos.json();
  listaTrimestres = await rTri.json();
  listaTareas = await rTareas.json();

  const selGrupo1N = document.getElementById("sel-grupo-1n");
  const filtroGrupo = document.getElementById("filtro-grupo-m2m");
  const prevFiltro = filtroGrupo.value;

  selGrupo1N.innerHTML = "";
  filtroGrupo.innerHTML = '<option value="">Todos los grupos</option>';
  listaGrupos.forEach((g) => {
    selGrupo1N.add(new Option(`${g.nombre} (${g.jornada})`, g.id));
    filtroGrupo.add(new Option(g.nombre, g.id));
  });
  filtroGrupo.value = prevFiltro;

  const selTarea1N = document.getElementById("sel-tarea-1n");
  selTarea1N.innerHTML = "";
  listaTareas.forEach((t) => {
    selTarea1N.add(new Option(etiquetaTarea(t), t.id));
  });

  const selTri = document.getElementById("sel-trimestre-m2m");
  const prevTri = selTri.value;
  selTri.innerHTML = "";
  listaTrimestres.forEach((tr) => {
    selTri.add(new Option(`${tr.nombre} (${tr.estado})`, tr.id));
  });
  if (prevTri && Array.from(selTri.options).some((o) => o.value === prevTri)) {
    selTri.value = prevTri;
  }

  cargarTareasDelTrimestre();
  renderResumenes();
}

document.addEventListener("DOMContentLoaded", () => {
  document.getElementById("sel-trimestre-m2m").addEventListener("change", cargarTareasDelTrimestre);
  document.getElementById("filtro-grupo-m2m").addEventListener("change", renderDualSelect);
  document.getElementById("buscar-disponibles").addEventListener("input", renderDualSelect);
  document.getElementById("buscar-asignados").addEventListener("input", renderDualSelect);

  document.getElementById("btn-agregar").addEventListener("click", () => {
    Array.from(document.getElementById("select-disponibles").selectedOptions).forEach((opt) =>
      tareasAsignadasIds.add(Number(opt.value))
    );
    renderDualSelect();
  });

  document.getElementById("btn-remover").addEventListener("click", () => {
    Array.from(document.getElementById("select-asignados").selectedOptions).forEach((opt) =>
      tareasAsignadasIds.delete(Number(opt.value))
    );
    renderDualSelect();
  });

  document.getElementById("btn-agregar-todos").addEventListener("click", () => {
    Array.from(document.getElementById("select-disponibles").options).forEach((opt) =>
      tareasAsignadasIds.add(Number(opt.value))
    );
    renderDualSelect();
  });

  document.getElementById("btn-remover-todos").addEventListener("click", () => {
    Array.from(document.getElementById("select-asignados").options).forEach((opt) =>
      tareasAsignadasIds.delete(Number(opt.value))
    );
    renderDualSelect();
  });

  document.getElementById("form-crear-grupo").addEventListener("submit", async (e) => {
    e.preventDefault();
    const nombre = document.getElementById("grupo-nombre").value.trim();
    const jornada = document.getElementById("grupo-jornada").value.trim() || "General";
    const resp = await fetch(API_GRUPOS, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": getCookie("csrftoken"),
      },
      body: JSON.stringify({ nombre, jornada }),
    });
    if (!resp.ok) {
      mostrarMensajeRel("Debes iniciar sesión o revisar los datos para crear el grupo.", true);
      return;
    }
    e.target.reset();
    mostrarMensajeRel("Grupo creado vía /api/grupos/.");
    await cargarTodo();
  });

  document.getElementById("form-asignar-grupo").addEventListener("submit", async (e) => {
    e.preventDefault();
    const grupoId = Number(document.getElementById("sel-grupo-1n").value);
    const tareaId = document.getElementById("sel-tarea-1n").value;
    const resp = await fetch(`${API_TAREAS}${tareaId}/`, {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": getCookie("csrftoken"),
      },
      body: JSON.stringify({ grupo: grupoId || null }),
    });
    if (!resp.ok) {
      mostrarMensajeRel("Debes iniciar sesión para asignar el grupo a la tarea.", true);
      return;
    }
    mostrarMensajeRel("Grupo asignado a la tarea vía PATCH.");
    await cargarTodo();
  });

  document.getElementById("form-crear-trimestre").addEventListener("submit", async (e) => {
    e.preventDefault();
    const nombre = document.getElementById("tri-nombre").value.trim();
    const fecha_inicio = document.getElementById("tri-inicio").value || null;
    const fecha_fin = document.getElementById("tri-fin").value || null;
    const estado = document.getElementById("tri-estado").value;
    const resp = await fetch(API_TRIMESTRES, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": getCookie("csrftoken"),
      },
      body: JSON.stringify({ nombre, fecha_inicio, fecha_fin, estado }),
    });
    if (!resp.ok) {
      mostrarMensajeRel("Debes iniciar sesión o revisar los datos para crear el trimestre.", true);
      return;
    }
    e.target.reset();
    mostrarMensajeRel("Trimestre creado vía /api/trimestres/.");
    await cargarTodo();
  });

  document.getElementById("form-asociar-trimestre").addEventListener("submit", async (e) => {
    e.preventDefault();
    const triId = document.getElementById("sel-trimestre-m2m").value;
    const resp = await fetch(`${API_TRIMESTRES}${triId}/`, {
      method: "PATCH",
      headers: {
        "Content-Type": "application/json",
        "X-CSRFToken": getCookie("csrftoken"),
      },
      body: JSON.stringify({ tareas: Array.from(tareasAsignadasIds) }),
    });
    if (!resp.ok) {
      mostrarMensajeRel("Debes iniciar sesión para guardar la asociación ManyToMany.", true);
      return;
    }
    mostrarMensajeRel("Asociación de tareas con el trimestre guardada vía PATCH.");
    await cargarTodo();
  });

  cargarTodo();
});