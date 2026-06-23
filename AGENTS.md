# App Automatizmos — Refactor

## Folder Structure

```
main.py                          → Launcher CTk (3 tabs, subprocess a cada tool)
│
├── core/                        ★ LÓGICA PURA (sin dependencias gráficas)
│   ├── __init__.py
│   ├── shared.py                ← CSV utilities, PATHS, normalizar_columnas, etc
│   │
│   ├── utilidades/              ★ Procesamiento CSV/archivos
│   │   ├── __init__.py
│   │   ├── counter.py           ← contar_csv(), exportar_conteo_excel()
│   │   ├── search.py            ← buscar_termino_en_csv()
│   │   ├── search_masive.py     ← buscar_multiples_terminos(), generar_resumen()
│   │   ├── extract.py           ← procesar_csvs(), guardar_reporte_csv()
│   │   ├── limpiador.py         ← limpiar_columnas_csv()
│   │   ├── crear_carpetas.py    ← calcular_nombre_carpeta(), crear_carpeta_trabajo()
│   │   └── generar_reporte_casos.py ← leer_casos_csv(), filtrar_casos(), formatear_bloques(), exportar_bloques_txt()
│   │
│   ├── database/                ★ Consultas a PostgreSQL
│   │   ├── __init__.py
│   │   ├── search_db.py         ← consultar_estudiante()
│   │   ├── search_masive_db.py  ← rastrear_ids_en_bd()
│   │   ├── historico.py         ← obtener_historico(), exportar_historico()
│   │   └── historico_masive.py  ← obtener_historico_masivo()
│   │
│   └── endpoints/               ★ Llamadas a APIs REST externas
│       ├── __init__.py
│       ├── uploader.py          ← asignar_actividad()
│       ├── change_group.py      ← cambiar_grupo()
│       ├── extraer_grupos.py    ← consultar_docentes(), filtrar_por_fecha(), exportar_grupos_csv()
│       ├── bulk_creation.py     ← cargar_csv_masivo()
│       ├── login_endpoint.py    ← login_admin()
│       └── consulta_docente.py  ← consultar_docente()
│
└── logi/                        ★ INTERFAZ (CTk) + Infraestructura
    ├── base_window.py           ← BaseWindow (ctk.CTk) — clase base
    ├── base_api_gui.py          ← BaseApiGUI — loop de IDs vía API
    ├── shared.py                ← tkinter file dialogs + re-export desde core.shared
    │
    ├── api_client.py            → stub, re-exporta desde infra.api_client
    ├── config.py                → stub, re-exporta desde infra.config
    ├── db.py                    → stub, re-exporta desde infra.db
    ├── logger.py                → stub, re-exporta desde infra.logger
    ├── mailer.py                → stub, re-exporta desde infra.mailer
    ├── contactos.py             → stub, re-exporta desde infra.contactos
    │
    ├── infra/                   ★ Infraestructura real
    │   ├── __init__.py
    │   ├── api_client.py        ← ApiClient — wrapper HTTP con Bearer auth
    │   ├── config.py            ← .env + endpoints + rutas de documentos
    │   ├── db.py                ← Database — helper PostgreSQL
    │   ├── logger.py            ← Logger a archivo
    │   ├── mailer.py            ← Envío de reportes por SMTP
    │   └── contactos.py         ← Lista de destinatarios
    │
    ├── utilidades/              ★ Tools CTk (importan core.utilidades.*)
    ├── database/                ★ Tools CTk (importan core.database.*)
    ├── endpoints/               ★ Tools CTk (importan core.endpoints.*)
    ├── ui/
    │   ├── themes.py
    │   └── widgets.py
    ├── sql/
    │   ├── __init__.py
    │   └── queries.py
    └── assets/                  ← 13 PNG icons
```

## Dual interface

| Interfaz | Cómo se usa |
|---|---|
| **CTk (ventanas)** | `python main.py` — launcher con 3 pestañas |
| **CLI (terminal)** | `python -c "from logi.x.y import main; main()"` o scripts directos |

Ambos comparten el mismo `core/` e `infra/`. No se duplica lógica.

## Core → UI Mapping

| Módulo core | Importado por UI (CTk) |
|---|---|
| `core.utilidades.counter` | `logi/utilidades/counter.py : ContadorEstudiantes` |
| `core.utilidades.extract` | `logi/utilidades/extract.py : ReporteSoporteApp` |
| `core.utilidades.search` | `logi/utilidades/search.py : BuscadorEstudiantes` |
| `core.utilidades.search_masive` | `logi/utilidades/searchMasive.py : BuscadorMasivoGUI` |
| `core.utilidades.limpiador` | `logi/utilidades/limpiador.py : LimpiadorGUI` |
| `core.utilidades.crear_carpetas` | `logi/utilidades/crearCarpetas.py : CrearCarpetasGUI` |
| `core.utilidades.generar_reporte_casos` | `logi/utilidades/generar_reporte_casos.py : GenerarReporteCasos` |
| `core.database.search_db` | `logi/database/searchDB.py : BuscadorDB` |
| `core.database.search_masive_db` | `logi/database/searchMasiveDB.py : RastreoMasivoDB` |
| `core.database.historico` | `logi/database/historico.py : HistoricoEstudiante` |
| `core.database.historico_masive` | `logi/database/historicoMasive.py : HistoricoMasivo` |
| `core.endpoints.uploader` | `logi/endpoints/uploader_gui.py : UploaderGUI` |
| `core.endpoints.change_group` | `logi/endpoints/changeGroup.py : ChangeGroup` |
| `core.endpoints.extraer_grupos` | `logi/endpoints/extraer_grupos.py : ExtraerGrupos` |
| `core.endpoints.bulk_creation` | `logi/endpoints/bulk_creation.py : BulkCreationGUI` |
| `core.endpoints.login_endpoint` | `logi/endpoints/loginEndpoint.py : LoginAdminGUI` |
| `core.endpoints.consulta_docente` | `logi/endpoints/consultaDocente.py : ConsultaDocente` |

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

| Theme | accent | hover | console | Usado en |
|---|---|---|---|---|
| `THEME_FUSHSIA` | #B90F83 | #8E0061 | #D946EF | counter, search, uploader, changeGroup, historico, crearCarpetas, generar_reporte_casos |
| `THEME_CYAN` | #07537E | #1481BB | #22D3EE | extract, searchMasive, bulk_creation, limpiador, searchMasiveDB, historicoMasive, loginEndpoint |
| `THEME_VIOLETA` | #680148 | #7B0E59 | #D946EF | extraer_grupos, searchDB |
| `THEME_GREEN` | #22C55E | #16A34A | #22C55E | consultaDocente |

## Conventions

- **CTk UI**: customtkinter dark theme (`#0F172A` bg, `#1E293B` cards, `#020617` console)
- **Core/Infra**: sin dependencia gráfica. `core/` importa desde `infra/`. `infra/` importa solo stdlib + requests + psycopg2.
- **Stubs**: `logi/api_client.py`, `config.py`, `db.py`, `logger.py`, `mailer.py`, `contactos.py` son re-export desde `infra/` para compatibilidad con imports legacy.
- **sys.path fix**: tools dentro de subcarpetas de `logi/` tienen dos inserts (`..` para logi/, `../..` para raíz)
  ```python
  import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..")); sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))
  ```
- **core/ imports**: `from core.utilidades.x import funcion`
- **infra/ imports**: `from infra.x import` (o desde los stubs en logi/ root)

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

## Key endpoints

- `URL_ACADEMICO`: `abblo_academico_financiero.json?periodos=X&id=Y` — datos del estudiante
- `URL_DOCENTES`: `ingles_docente_grupo.json?periodos=X` — docentes + id_grupo + fec_fin
- Teacher matching via `id_grupo` (numérico, no `num_grupo`)
- `ext_group_id` formato: `{id_grupo}-{ignore}-{ignore}-{grupo_nombre}`; comparación usa primer segmento
