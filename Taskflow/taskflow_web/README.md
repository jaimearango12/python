# TaskFlow — Administrador de Tareas (IC002.2 FLIC00168.T1)

Evolución desde CLI en terminal (`taskflow_terminal`) hasta aplicación Web Django relacional + API REST + Frontend JS + Docker (`taskflow_web`).

## Modelo Relacional
- `Grupo` -> `Tarea` (OneToMany / ManyToOne vía `ForeignKey`)
- `Trimestre` <-> `Tarea` (ManyToMany con `fecha_inicio`, `fecha_fin` y `estado`)

## Arranque local
1. `python -m venv venv && source venv/bin/activate` (Windows: `venv\Scripts\activate`)
2. `pip install -r requirements.txt`
3. Copiar `.env.example` a `.env`
4. `python manage.py migrate`
5. `python manage.py createsuperuser`
6. `python manage.py test && python manage.py runserver`

## Rutas principales
- Vista HTML: `http://127.0.0.1:8000/tareas/`
- Grupos y Trimestres (1:N y N:M): `http://127.0.0.1:8000/tareas/relaciones/`
- Panel Frontend JS (`fetch` API): `http://127.0.0.1:8000/tareas/frontend/`
- API REST CRUD: `http://127.0.0.1:8000/api/tareas/`, `/api/grupos/` y `/api/trimestres/`

## Docker
`docker compose up --build`