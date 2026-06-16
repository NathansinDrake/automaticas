import threading
import requests
import customtkinter as ctk
from base_window import BaseWindow


class ConsultaGrupo(BaseWindow):
    APP_TITLE = "Consulta Grupo + Fecha Fin"
    WIDTH = 750
    HEIGHT = 580
    COLOR_ACCENT = "#0C4A6E"
    COLOR_HOVER = "#075985"
    COLOR_CONSOLE = "#22D3EE"
    CONSOLE_HEIGHT = 200

    URL_ACADEMICO = "http://190.60.75.134/searches/abblo_academico_financiero.json"
    URL_DOCENTES = "http://190.60.75.134/searches/ingles_docente_grupo.json"

    def build_ui(self):
        self.build_header("🔍 CONSULTAR GRUPO + FECHA FIN", self.COLOR_ACCENT)

        frame = self.build_input_frame()

        ctk.CTkLabel(
            frame, text="C\u00e9dula del Estudiante:",
            font=ctk.CTkFont(family="Bahnschrift", size=13)
        ).pack(pady=(18, 5))
        self.entry_cedula = ctk.CTkEntry(
            frame, placeholder_text="Ej: 1031653025",
            width=280, height=38, font=ctk.CTkFont(family="Consolas", size=14)
        )
        self.entry_cedula.pack(pady=4)
        self.bind_enter(self.entry_cedula, self.ejecutar)

        ctk.CTkLabel(
            frame, text="Periodo:",
            font=ctk.CTkFont(family="Bahnschrift", size=13)
        ).pack()
        self.entry_periodo = ctk.CTkEntry(
            frame, width=200, height=38,
            font=ctk.CTkFont(family="Consolas", size=14)
        )
        self.entry_periodo.insert(0, "20261")
        self.entry_periodo.pack(pady=4)
        self.bind_enter(self.entry_periodo, self.ejecutar)

        self.btn_ejecutar = ctk.CTkButton(
            self, text="🔍 CONSULTAR",
            fg_color=self.COLOR_ACCENT, hover_color=self.COLOR_HOVER,
            height=45, font=ctk.CTkFont(family="Bahnschrift", size=14, weight="bold"),
            command=self.ejecutar
        )
        self.btn_ejecutar.pack(pady=(10, 0))

        self.build_progress(self.COLOR_ACCENT)
        self.build_console(self.COLOR_CONSOLE, self.CONSOLE_HEIGHT)
        self.focus_first(self.entry_cedula)

    def ejecutar(self):
        cedula = self.entry_cedula.get().strip()
        periodo = self.entry_periodo.get().strip()

        if not cedula:
            self.log("⚠️ Ingresa la c\u00e9dula del estudiante.")
            return
        if not periodo:
            self.log("⚠️ Ingresa el periodo.")
            return

        self.disable_controls(disabled=True)
        self.clear_console()
        self._cancelar = False
        threading.Thread(
            target=self.proceso,
            args=(cedula, periodo),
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

    def _get_json(self, url, params, label):
        try:
            resp = requests.get(url, params=params, timeout=20)
            resp.raise_for_status()
            data = resp.json()
            return data if isinstance(data, list) else [data]
        except Exception as e:
            self.log(f"⚠️ {label}: {e}")
            return None

    def proceso(self, cedula, periodo):
        self.log("🌐 Consultando endpoint acad\u00e9mico...")
        self.update_progress(1, 3)

        data_academico = self._get_json(
            self.URL_ACADEMICO,
            {"periodos": periodo, "id": cedula},
            "Error al consultar datos acad\u00e9micos"
        )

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
        data_docentes = self._get_json(
            self.URL_DOCENTES,
            {"periodos": periodo},
            "Error al consultar docentes"
        )

        self.update_progress(2, 3)

        docente = None
        if data_docentes and id_grupo:
            for d in data_docentes:
                if str(d.get("id_grupo") or "") == id_grupo:
                    docente = d
                    break

        self.update_progress(3, 3)
        self._mostrar_resultado(cedula, nombre, materia, num_grupo, docente)
        self.reset_buttons()

    def _mostrar_resultado(self, cedula, nombre, materia, num_grupo, docente):
        nom_doc = docente.get("nom_docente", "") if docente else ""
        doc_id = docente.get("doc_docente", "") if docente else ""
        fec_fin = ""
        if docente:
            raw = docente.get("fec_fin") or ""
            fec_fin = raw[:10] if len(raw) >= 10 else raw

        self.log("")
        self.log("\u2550" * 55)
        self.log("          ✅ RESULTADO")
        self.log("\u2550" * 55)
        self.log(f"  Usuario: {cedula}")
        self.log(f"  Nombre: {nombre}")
        self.log(f"  Materia: {materia}")
        self.log(f"  Grupo: {num_grupo}  (id_grupo: {docente.get('id_grupo', '') if docente else ''})")
        if nom_doc:
            self.log(f"  Docente: {nom_doc} {doc_id}")
        if fec_fin:
            self.log(f"  Fecha fin: {fec_fin}")
        self.log("")
        self.log("📋 TEXTO PARA COPIAR Y PEGAR:")
        self.log("-" * 55)
        self.log(f"Usuario: {cedula}")
        self.log(f"Aspirante: {nombre}")
        self.log(f"Nivel: {materia} \u2014 {num_grupo} \u2014 {nom_doc or 'PENDIENTE'}{f' {doc_id}' if doc_id else ''}")
        if fec_fin:
            self.log(f"Fecha fin: {fec_fin}")
        self.log("-" * 55)


if __name__ == "__main__":
    app = ConsultaGrupo()
    app.mainloop()
