# App Automatizmos

## Architecture

```
main.py  →  Panel de Control (customtkinter)
 └── logi/
      ├── base_window.py        ← BaseWindow — clase base para TODAS las ventanas
      │    ├── base_api_gui.py  ← BaseApiGUI — tools con API (loop de IDs)
      │    │    ├── uploader_gui.py   — Asignar actividades vía API (POST)
      │    │    └── changeGroup.py    — Cambiar grupo vía API (GET)
      │    ├── bulk_creation.py  — Carga masiva CSV a endpoint
      │    ├── loginEndpoint.py  — Login admin, obtiene token
      │    ├── extract.py        — Normalizar y concatenar CSVs
      │    ├── counter.py        — Contar filas + exportar Excel
      │    ├── search.py         — Buscar texto en CSVs
      │    ├── searchMasive.py   — Buscar múltiples términos + Excel
      │    ├── searchDB.py       — Consultar PostgreSQL
      │    ├── limpiador.py      — Eliminar columnas de CSVs
      │    ├── comparador.py     — Comparar IDs contra reporte
      │    ├── crearCarpetas.py  — Crear carpeta con fecha
      │    └── historico.py      — Histórico académico por alumno
      ├── api_client.py          ← ApiClient — wrapper HTTP con Bearer auth
      ├── utilidades.py          ← Funciones compartidas (CSV, paths, file dialogs)
      ├── mailer.py              ← Envío de reportes por SMTP
      ├── contactos.py           ← Lista de destinatarios
      └── assets/                ← 13 PNG icons (19×19)
```

## Inheritance

```
BaseWindow (ctk.CTk)
 ├── BaseApiGUI  →  uploader_gui.py, changeGroup.py
 ├── bulk_creation.py
 ├── loginEndpoint.py
 ├── historico.py
 ├── extract.py, counter.py, search.py, searchMasive.py
 ├── searchDB.py
 ├── limpiador.py, comparador.py
 └── crearCarpetas.py
```

## Conventions

- **UI**: customtkinter, dark theme (`#0F172A` bg, `#1E293B` cards, `#020617` console)
- **BaseWindow**: provides `log()`, `update_progress()`, `reset_buttons()`, `on_escape()`, `bind_enter()`, `build_header()`, `build_progress()`, `build_console()`, `build_action_buttons()`, `build_input_frame()`, `disable_controls()`, `clear_console()`, `focus_first()`
- **Threading**: all blocking work runs in `threading.Thread`; UI updates via `self.after()`
- **Emojis**: ✅ ❌ 🚫 ⚠️ 🛑 🚀 📊 🔍 📂 💾 📧 🧹 ✨ ⏳ ⏱️ 🏁 📁 (preferred over Unicode symbols)
- **Log format**: `self.log("msg")` — thread-safe, auto-scroll
- **Imports**: explicit, no wildcards. Each file imports `customtkinter as ctk` if using ctk widgets
- **Environment**: `.env` at project root, loaded via `python-dotenv`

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

- **Enter**: ejecutar acción principal (en casi todos los módulos)
- **Escape**: cancelar proceso en curso

## Style

- Fonts: `Segoe UI` (headers), `Bahnschrift` (buttons), `Consolas` (console/logs)
- Buttons: corner_radius=12, height=45, bold Bahnschrift 15
- Console: #020617 bg, monospace Consolas 11
