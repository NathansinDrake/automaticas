# App Automatizmos

## Folder Structure

```
main.py                          → Launcher 3 tabs (subprocess a cada tool)
logi/
 ├── base_window.py              ← BaseWindow — clase base para TODAS las ventanas
 ├── base_api_gui.py             ← BaseApiGUI — tools con loop de IDs vía API
 ├── api_client.py               ← ApiClient — wrapper HTTP con Bearer auth
 ├── config.py                   ← .env + endpoints + rutas de documentos
 ├── db.py                       ← Database — helper PostgreSQL
 ├── shared.py                   ← Funciones compartidas (CSV, file dialogs, PATHS)
 ├── logger.py                   ← Logger a archivo en ~/Documents/Documentacion/logs/
 ├── mailer.py                   ← Envío de reportes por SMTP
 ├── contactos.py                ← Lista de destinatarios
 │
 ├── endpoints/                  ★ Tools que consumen APIs REST externas
 │   ├── uploader_gui.py         — Asignar actividades vía API (POST)
 │   ├── changeGroup.py          — Cambiar grupo vía API (GET)
 │   ├── extraer_grupos.py       — Bulk/individual group extraction por fec_fin
 │   ├── bulk_creation.py        — Carga masiva CSV a endpoint
 │   ├── loginEndpoint.py        — Login admin, obtiene token
 │   └── consultaDocente.py      — Consulta docente desde endpoints
 │
 ├── database/                   ★ Tools que consultan PostgreSQL
 │   ├── searchDB.py             — Buscar estudiante (endpoint + BD cotejado)
 │   ├── searchMasiveDB.py       — Rastreo masivo desde TXT
 │   ├── historico.py            — Histórico académico por alumno
 │   └── historicoMasive.py      — Histórico masivo desde TXT
 │
 ├── utilidades/                 ★ Tools de procesamiento CSV/archivos
 │   ├── counter.py              — Contar filas + exportar Excel
 │   ├── extract.py              — Normalizar y concatenar CSVs
 │   ├── search.py               — Buscar texto en CSVs
 │   ├── searchMasive.py         — Buscar múltiples términos + Excel
 │   ├── limpiador.py            — Eliminar columnas de CSVs
 │   ├── crearCarpetas.py        — Crear carpeta con fecha
 │   └── generar_reporte_casos.py— Genera reporte desde plantilla CSV
 │
 ├── sql/
 │   ├── __init__.py
 │   └── queries.py              ← Consultas SQL reutilizables
 │
 ├── ui/
 │   ├── __init__.py
 │   ├── themes.py               ← Temas de color + specs de fuentes (tuplas)
 │   └── widgets.py              ← Widget factories estilizados
 │
 └── assets/                     ← 13 PNG icons (19×19)
```

## Inheritance

```
BaseWindow (ctk.CTk) — THEME resuelve colores automáticamente
 ├── BaseApiGUI      → uploader_gui.py, changeGroup.py
 ├── extraer_grupos.py, bulk_creation.py, loginEndpoint.py
 ├── consultaDocente.py, searchDB.py, searchMasiveDB.py
 ├── historico.py, historicoMasive.py
 ├── counter.py, extract.py, search.py, searchMasive.py
 ├── limpiador.py, crearCarpetas.py, generar_reporte_casos.py
```

## Theme System

Cada subclase define `THEME = THEME_FUSHSIA` (o `_CYAN`, `_VIOLETA`, `_GREEN`, etc.)
y los métodos `build_header()`, `build_progress()`, `build_console()`, `build_action_buttons()`
toman los colores de `self.THEME` automáticamente — sin pasar colores manuales.

| Theme | accent | hover | console | Usado en |
|---|---|---|---|---|
| `THEME_FUSHSIA` | #B90F83 | #8E0061 | #D946EF | counter, search, uploader, changeGroup, historico, crearCarpetas, generar_reporte_casos |
| `THEME_CYAN` | #07537E | #1481BB | #22D3EE | extract, searchMasive, bulk_creation, limpiador, searchMasiveDB, historicoMasive, loginEndpoint |
| `THEME_VIOLETA` | #680148 | #7B0E59 | #D946EF | extraer_grupos, searchDB |
| `THEME_GREEN` | #22C55E | #16A34A | #22C55E | consultaDocente |

## Conventions

- **UI**: customtkinter dark theme (`#0F172A` bg, `#1E293B` cards, `#020617` console)
- **Theme**: cada clase tiene `THEME = THEME_*`; `build_*` usan `self.THEME` sin args extra
- **BaseWindow**: `log()`, `update_progress()`, `reset_buttons()`, `disable_controls()`, `build_header/progress/console/action_buttons/input_frame`, `clear_console()`, `focus_first()`, `on_escape()`, `bind_enter()`
- **Threading**: todo el trabajo bloqueante en `threading.Thread`; UI updates via `self.after()`
- **Emojis**: ✅ ❌ 🚫 ⚠️ 🛑 🚀 📊 🔍 📂 💾 📧 🧹 ✨ ⏳ ⏱️ 🏁 📁
- **Log format**: `self.log("msg")` — thread-safe, auto-scroll
- **Imports**: explícitos, sin wildcards. Cada tool importa solo lo que necesita
- **sys.path fix**: cada tool en subcarpeta tiene `import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))` al inicio para poder lanzarse como subprocess desde main.py
- **Environment**: `.env` en raíz del proyecto, cargado vía `python-dotenv`
- **Config**: `config.py` tiene endpoints, DB_CONFIG, rutas de documentos. Sin constantes de color (están en `ui/themes.py`)

## Dependencies

```
customtkinter, Pillow, pandas, requests, python-dotenv, psycopg2-binary, openpyxl
```

## .env variables

| Variable | Purpose |
|---|---|
| `URL_ENDPOINT_CREATE_ATCTIVITY` | POST asignar actividad |
| `URL_ENDPOINT_CHANGE_GROUP` | GET cambio de grupo |
| `URL_BULK_CREATION` | POST carga masiva CSV |
| `URL_AUTH_ADMIN` | POST login admin |
| `API_TOKEN_ABBLO` | Bearer token |
| `API_TOKEN_PABBLO` | Bearer token (actividades) |
| `DB_HOST/DB_NAME/DB_USER/DB_PASS/DB_PORT` | PostgreSQL |
| `SMTP_SERVER/PORT/REMITENTE/PASSWORD` | Correo SMTP |

## Keyboard shortcuts

- **Enter**: ejecutar acción principal
- **Escape**: cancelar proceso en curso

## Style

- Fonts: `Segoe UI` (headers), `Bahnschrift` (buttons), `Consolas` (console)
- Buttons: corner_radius=12, height=45, bold Bahnschrift 15
- Console: #020617 bg, monospace Consolas 11

## Key endpoints

- `URL_ACADEMICO`: `abblo_academico_financiero.json?periodos=X&id=Y` — datos del estudiante
- `URL_DOCENTES`: `ingles_docente_grupo.json?periodos=X` — docentes + id_grupo + fec_fin
- Teacher matching via `id_grupo` (numérico, no `num_grupo`)
- `ext_group_id` formato: `{id_grupo}-{ignore}-{ignore}-{grupo_nombre}`; comparación usa primer segmento
