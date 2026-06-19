import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import os
import csv
import threading
from base_window import BaseWindow
from api_client import get_json
from config import URL_ACADEMICO, URL_DOCENTES, DIR_GRUPOS_FIN
from ui.themes import THEME_VIOLETA
from ui.widgets import make_label, make_entry, make_button


class ExtraerGrupos(BaseWindow):
    APP_TITLE: str = "Extraer Grupos por Fecha Fin"
    WIDTH: int = 720
    HEIGHT: int = 600
    CONSOLE_HEIGHT: int = 240

    def build_ui(self):
        self.build_header("📋 EXTRAER GRUPOS POR FECHA", THEME_VIOLETA["accent"])

        frame = self.build_input_frame()

        make_label(frame, "Periodo:").pack(pady=(14, 4))
        self.entry_periodo = make_entry(frame, default="20261", width=220)
        self.entry_periodo.pack(pady=4)

        make_label(frame, "C\u00e9dula del Estudiante (opcional):").pack(pady=(10, 4))
        self.entry_cedula = make_entry(frame, placeholder="Ej: 1140910831 \u2014 dejar vac\u00edo para bulk")
        self.entry_cedula.pack(pady=4)
        self.bind_enter(self.entry_cedula, self.ejecutar)

        make_label(frame, "Fecha fin (AAAA-MM-DD) \u2014 solo para bulk:").pack(pady=(10, 4))
        self.entry_fecha = make_entry(frame, default="2026-06-15", width=220)
        self.entry_fecha.pack(pady=4)
        self.bind_enter(self.entry_fecha, self.ejecutar)

        self.btn_ejecutar = make_button(self, "🔍 EJECUTAR", THEME_VIOLETA["accent"], THEME_VIOLETA["hover"], self.ejecutar)
        self.btn_ejecutar.pack(pady=(12, 0))

        self.build_progress(THEME_VIOLETA["accent"])
        self.build_console(THEME_VIOLETA["console"], self.CONSOLE_HEIGHT)
        self.focus_first(self.entry_periodo)

    def ejecutar(self):
        periodo = self.entry_periodo.get().strip()
        cedula = self.entry_cedula.get().strip()
        fecha = self.entry_fecha.get().strip()

        if not periodo:
            self.log("⚠️ Ingresa el periodo.")
            return
        if not cedula and not fecha:
            self.log("⚠️ Ingresa una c\u00e9dula (modo estudiante) o una fecha (modo bulk).")
            return

        self.disable_controls(disabled=True)
        self.clear_console()
        self._cancelar = False
        threading.Thread(target=self.proceso, args=(periodo, cedula, fecha), daemon=True).start()

    def proceso(self, periodo: str, cedula: str, fecha: str):
        if cedula:
            self._modo_estudiante(periodo, cedula)
        else:
            self._modo_bulk(periodo, fecha)

    # ─── MODO ESTUDIANTE ──────────────────────────────────────

    def _modo_estudiante(self, periodo: str, cedula: str):
        self.log("🌐 Consultando endpoint acad\u00e9mico...")
        self.update_progress(1, 2)

        data_academico = get_json(URL_ACADEMICO, {"periodos": periodo, "id": cedula})

        if not data_academico:
            self.log("❌ No se encontraron datos acad\u00e9micos para esta c\u00e9dula.")
            self.reset_buttons()
            return

        alumno = data_academico[0]
        id_grupo = str(alumno.get("id_grupo") or "")
        num_grupo = alumno.get("num_grupo", "")
        materia = alumno.get("nom_materia", "")
        nombre = alumno.get("nombre_cliente", "")
        self.log(f"✅ {nombre} \u2014 {materia} \u2014 Grupo {num_grupo} (id_grupo={id_grupo})")

        self.log("🌐 Consultando endpoint de docentes...")
        data_docentes = get_json(URL_DOCENTES, {"periodos": periodo})
        self.update_progress(2, 2)

        docente = None
        if data_docentes and id_grupo:
            for d in data_docentes:
                if str(d.get("id_grupo") or "") == id_grupo:
                    docente = d
                    break

        if docente:
            nom_doc = docente.get("nom_docente", "") or ""
            doc_id = docente.get("doc_docente", "") or ""
            raw = docente.get("fec_fin") or ""
            fec_fin = raw[:10] if len(raw) >= 10 else raw

            self.log("")
            self.log("\u2550" * 55)
            self.log("          \u2705 COINCIDE")
            self.log("\u2550" * 55)
            self.log(f"  Usuario: {cedula}")
            self.log(f"  Nombre: {nombre}")
            self.log(f"  Materia: {materia}")
            self.log(f"  Grupo: {num_grupo}")
            self.log(f"  Docente: {nom_doc} {doc_id}")
            self.log(f"  Fecha fin: {fec_fin}")
            self.log("")
            self.log("📋 TEXTO PARA COPIAR Y PEGAR:")
            self.log("-" * 55)
            self.log(f"Usuario: {cedula}")
            self.log(f"Nombre: {nombre}")
            self.log(f"Materia: {materia}")
            self.log(f"Grupo: {num_grupo}")
            self.log(f"Docente: {nom_doc} {doc_id}".strip())
            self.log(f"Fecha fin: {fec_fin}")
            self.log("-" * 55)
        else:
            self.log("")
            self.log("\u2550" * 55)
            self.log("          \u274c NO COINCIDE")
            self.log("\u2550" * 55)
            self.log(f"  Usuario: {cedula}")
            self.log(f"  Nombre: {nombre}")
            self.log(f"  Materia: {materia}")
            self.log(f"  Grupo: {num_grupo}")
            self.log(f"  Grupo no encontrado en endpoint docente (id_grupo={id_grupo})")
            self.log("\u2550" * 55)

        self.reset_buttons()

    # ─── MODO BULK ────────────────────────────────────────────

    def _modo_bulk(self, periodo: str, fecha: str):
        self.log(f"🌐 Consultando endpoint de docentes (periodo={periodo})...")
        self.update_progress(1, 3)

        data = get_json(URL_DOCENTES, {"periodos": periodo}, timeout=30)

        if data is None:
            self.log("❌ Error al consultar endpoint de docentes.")
            self.reset_buttons()
            return

        if not data:
            self.log("⚠️ El endpoint devolvi\u00f3 una lista vac\u00eda.")
            self.reset_buttons()
            return

        self.log(f"✅ Endpoint respondi\u00f3 con {len(data)} registros totales.")
        self.update_progress(2, 3)
        self.log(f"🔍 Filtrando grupos con fec_fin = {fecha}...")

        matching = []
        for d in data:
            fec_fin = d.get("fec_fin", "")
            if isinstance(fec_fin, str) and fec_fin.startswith(fecha):
                matching.append(d)

        self.update_progress(3, 3)

        if not matching:
            self.log(f"❌ Ning\u00fan grupo termina en {fecha}.")
            self.reset_buttons()
            return

        self.log("")
        self.log("\u2550" * 55)
        self.log(f"          \u2705 {len(matching)} GRUPO(S) ENCONTRADO(S)")
        self.log("\u2550" * 55)
        self.log(f"  Fecha filtro: {fecha}")
        self.log("")

        rows = []
        for i, g in enumerate(matching, 1):
            id_grupo = g.get("id_grupo") or ""
            num_grupo = g.get("num_grupo") or ""
            nom_docente = g.get("nom_docente") or ""
            doc_docente = g.get("doc_docente") or ""
            fec_fin = g.get("fec_fin") or ""
            fec_fin_clean = fec_fin.split("T")[0] if "T" in str(fec_fin) else fec_fin
            nom_materia = g.get("nom_materia") or ""

            self.log(f"  {i}. {nom_materia} \u2014 {num_grupo}")
            self.log(f"     Docente: {nom_docente} ({doc_docente})")
            self.log(f"     Fecha fin: {fec_fin_clean}")
            self.log(f"     ID grupo: {id_grupo}")
            self.log("")

            rows.append({"id_grupo": id_grupo, "num_grupo": num_grupo, "materia": nom_materia, "docente_nombre": nom_docente, "docente_id": doc_docente, "fecha_fin": fec_fin_clean})

        os.makedirs(DIR_GRUPOS_FIN, exist_ok=True)
        csv_path = os.path.join(DIR_GRUPOS_FIN, f"grupos_fin_{fecha}.csv")

        try:
            with open(csv_path, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.DictWriter(f, fieldnames=["id_grupo", "num_grupo", "materia", "docente_nombre", "docente_id", "fecha_fin"])
                writer.writeheader()
                writer.writerows(rows)
            self.log(f"💾 CSV guardado: {csv_path}")
        except Exception as e:
            self.log(f"⚠️ Error al guardar CSV: {e}")

        self.reset_buttons()


if __name__ == "__main__":
    app = ExtraerGrupos()
    app.mainloop()
