import os
import csv
import threading
import requests
import customtkinter as ctk
from dotenv import load_dotenv
from base_window import BaseWindow

load_dotenv()


class ExtraerGrupos(BaseWindow):
    APP_TITLE = "Extraer Grupos por Fecha Fin"
    WIDTH = 680
    HEIGHT = 580
    COLOR_CONSOLE = "#D946EF"
    CONSOLE_HEIGHT = 260

    URL_DOCENTES = "http://190.60.75.134/searches/ingles_docente_grupo.json"

    def build_ui(self):
        self.build_header("📋 EXTRAER GRUPOS POR FECHA", "#680148")

        frame = self.build_input_frame()

        ctk.CTkLabel(
            frame, text="Periodo:",
            font=ctk.CTkFont(family="Bahnschrift", size=13)
        ).pack(pady=(14, 4))
        self.entry_periodo = ctk.CTkEntry(
            frame, width=220, height=38,
            font=ctk.CTkFont(family="Consolas", size=14)
        )
        self.entry_periodo.insert(0, "20261")
        self.entry_periodo.pack(pady=4)
        self.bind_enter(self.entry_periodo, self.ejecutar)

        ctk.CTkLabel(
            frame, text="Fecha fin (AAAA-MM-DD):",
            font=ctk.CTkFont(family="Bahnschrift", size=13)
        ).pack(pady=(10, 4))
        self.entry_fecha = ctk.CTkEntry(
            frame, width=220, height=38,
            font=ctk.CTkFont(family="Consolas", size=14)
        )
        self.entry_fecha.insert(0, "2026-06-15")
        self.entry_fecha.pack(pady=4)
        self.bind_enter(self.entry_fecha, self.ejecutar)

        self.btn_ejecutar = ctk.CTkButton(
            self, text="🔍 EXTRAER GRUPOS",
            fg_color="#680148", hover_color="#7B0E59",
            height=45, font=ctk.CTkFont(family="Bahnschrift", size=14, weight="bold"),
            command=self.ejecutar
        )
        self.btn_ejecutar.pack(pady=(12, 0))

        self.build_progress("#680148")
        self.build_console(self.COLOR_CONSOLE, self.CONSOLE_HEIGHT)
        self.focus_first(self.entry_periodo)

    def ejecutar(self):
        periodo = self.entry_periodo.get().strip()
        fecha = self.entry_fecha.get().strip()

        if not periodo:
            self.log("⚠️ Ingresa el periodo.")
            return
        if not fecha:
            self.log("⚠️ Ingresa la fecha fin (AAAA-MM-DD).")
            return

        self.disable_controls()
        self.clear_console()
        self._cancelar = False
        threading.Thread(
            target=self.proceso,
            args=(periodo, fecha),
            daemon=True
        ).start()

    def disable_controls(self, disabled=True):
        if hasattr(self, 'btn_ejecutar'):
            self.btn_ejecutar.configure(state="disabled" if disabled else "normal")

    def reset_buttons(self, texto_reset=None):
        self.after(0, lambda: self._reset_buttons_ui(texto_reset))

    def _reset_buttons_ui(self, texto_reset=None):
        if hasattr(self, 'btn_ejecutar'):
            self.btn_ejecutar.configure(state="normal")

    def proceso(self, periodo, fecha):
        self.log(f"🌐 Consultando endpoint de docentes (periodo={periodo})...")
        self.update_progress(1, 3)

        try:
            resp = requests.get(
                self.URL_DOCENTES,
                params={"periodos": periodo},
                timeout=30
            )
            resp.raise_for_status()
            data = resp.json()
        except Exception as e:
            self.log(f"❌ Error al consultar endpoint: {e}")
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
        self.log(f"          ✅ {len(matching)} GRUPO(S) ENCONTRADO(S)")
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

            rows.append({
                "id_grupo": id_grupo,
                "num_grupo": num_grupo,
                "materia": nom_materia,
                "docente_nombre": nom_docente,
                "docente_id": doc_docente,
                "fecha_fin": fec_fin_clean
            })

        docs_dir = os.path.join(os.path.expanduser("~"), "Documents", "Documentacion", "Grupos Fin")
        os.makedirs(docs_dir, exist_ok=True)
        csv_path = os.path.join(docs_dir, f"grupos_fin_{fecha}.csv")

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
