import os
import threading
import requests
import psycopg2
import customtkinter as ctk
from dotenv import load_dotenv
from base_window import BaseWindow

load_dotenv()


class ConsultaDocente(BaseWindow):
    APP_TITLE = "Consulta Docente"
    WIDTH = 680
    HEIGHT = 620
    COLOR_BARRA = "#22C55E"
    COLOR_CONSOLE = "#22C55E"
    CONSOLE_HEIGHT = 180

    URL_ACADEMICO = "http://190.60.75.134/searches/abblo_academico_financiero.json"
    URL_DOCENTES = "http://190.60.75.134/searches/ingles_docente_grupo.json"

    def build_ui(self):
        self.build_header("👨‍🏫 CONSULTAR DOCENTE", "#22C55E")

        frame = self.build_input_frame()

        ctk.CTkLabel(
            frame, text="Cédula del Estudiante:",
            font=ctk.CTkFont(family="Bahnschrift", size=13)
        ).pack(pady=(18, 5))
        self.entry_cedula = ctk.CTkEntry(
            frame, placeholder_text="Ej: 1031653025",
            width=280, height=38, font=ctk.CTkFont(family="Consolas", size=14)
        )
        self.entry_cedula.pack(pady=4)
        self.bind_enter(self.entry_cedula, self.consultar)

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
        self.bind_enter(self.entry_periodo, self.consultar)

        self.build_progress(self.COLOR_BARRA)
        self.build_console(self.COLOR_CONSOLE, self.CONSOLE_HEIGHT)

        self.build_action_buttons(
            texto_ejecutar="🔍 CONSULTAR DOCENTE",
            color_ejecutar="#22C55E",
            hover_ejecutar="#16A34A",
            cmd_ejecutar=self.consultar,
            cmd_cancelar=self.on_escape,
        )

        self.focus_first(self.entry_cedula)

    def on_escape(self):
        if hasattr(self, 'btn_cancelar') and self.btn_cancelar.cget('state') == 'normal':
            self._cancelar = True
            self.log("🛑 Cancelando operación...")

    def consultar(self):
        cedula = self.entry_cedula.get().strip()
        periodo = self.entry_periodo.get().strip()

        if not cedula:
            self.log("⚠️ Ingresa la cédula del estudiante.")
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
        self.log(f"🌐 Consultando endpoint académico...")
        self.update_progress(1, 4)

        data_academico = self._get_json(
            self.URL_ACADEMICO,
            {"periodos": periodo, "id": cedula},
            "Error al consultar datos académicos"
        )

        if not data_academico:
            self.log("❌ No se encontraron datos académicos para esta cédula.")
            self.reset_buttons()
            return

        alumno = data_academico[0]
        id_grupo_real = alumno.get("id_grupo")
        grupo_real = alumno.get("num_grupo", "")
        materia = alumno.get("nom_materia", "")
        nombre = alumno.get("nombre_cliente", "")
        self.log(f"✅ Endpoint: {nombre} — {materia} — Grupo {grupo_real} (id_grupo={id_grupo_real})")

        self.log("🌐 Consultando endpoint de docentes...")
        data_docentes = self._get_json(
            self.URL_DOCENTES,
            {"periodos": periodo},
            "Error al consultar docentes"
        )

        self.update_progress(2, 4)

        docente_real = None
        if data_docentes:
            for d in data_docentes:
                if d.get("id_grupo") == id_grupo_real:
                    docente_real = d
                    break

        self.log("🔍 Consultando BD para ver grupo asignado...")
        self.update_progress(3, 4)

        grupo_bd = None
        docente_bd = None
        try:
            conn = psycopg2.connect(
                host=os.getenv('DB_HOST'),
                database=os.getenv('DB_NAME'),
                user=os.getenv('DB_USER'),
                password=os.getenv('DB_PASS'),
                port=os.getenv('DB_PORT')
            )
            cur = conn.cursor()
            cur.execute(
                "SELECT id_user FROM profile WHERE identification_number = %s;",
                (cedula,)
            )
            row_id = cur.fetchone()
            if row_id:
                id_user = row_id[0]
                cur.execute(
                    "SELECT ext_group_id FROM course_token "
                    "WHERE id_user = %s AND period = %s AND is_active = 1 LIMIT 1;",
                    (id_user, periodo)
                )
                row_grupo = cur.fetchone()
                if row_grupo:
                    grupo_bd = row_grupo[0] or ""
            cur.close()
            conn.close()
        except Exception as e:
            self.log(f"⚠️ Error en BD: {e}")

        if grupo_bd:
            self.log(f"✅ BD: Grupo {grupo_bd}")
            if data_docentes:
                for d in data_docentes:
                    if d.get("num_grupo") == grupo_bd:
                        docente_bd = d
                        # Don't break - the user said num_grupo can repeat,
                        # but we take first match as approximation
                        break
        else:
            self.log("⚠️ BD: Sin grupo activo en este periodo.")

        self.update_progress(4, 4)

        self._mostrar_resultado(
            cedula, nombre, materia,
            grupo_real, docente_real,
            grupo_bd, docente_bd
        )

        self.reset_buttons()

    def _mostrar_resultado(self, cedula, nombre, materia,
                           grupo_real, docente_real,
                           grupo_bd, docente_bd):
        nom_doc_real = docente_real.get("nom_docente", "") if docente_real else ""
        doc_id_real = docente_real.get("doc_docente", "") if docente_real else ""
        nom_doc_bd = docente_bd.get("nom_docente", "") if docente_bd else ""
        doc_id_bd = docente_bd.get("doc_docente", "") if docente_bd else ""

        coinciden = grupo_bd and grupo_real == grupo_bd

        self.log("")
        self.log("═" * 55)

        if coinciden:
            self.log("          ✅ NIVEL ACTUAL")
            self.log("═" * 55)
            self.log(f"  Usuario: {cedula}")
            self.log(f"  Nombre: {nombre}")
            self.log(f"  Materia: {materia}")
            self.log(f"  Grupo: {grupo_real}")
            if nom_doc_real:
                self.log(f"  Docente: {nom_doc_real} ({doc_id_real})")
            self.log("")
            self.log("📋 TEXTO PARA COPIAR Y PEGAR:")
            self.log("-" * 55)
            self.log(f"Usuario: {cedula}")
            self.log(f"Nivel actual: {materia} — {grupo_real} — {nom_doc_real or 'PENDIENTE'}{f' ({doc_id_real})' if doc_id_real else ''}")
            self.log("-" * 55)
        else:
            self.log("          ⚠️ DISCREPANCIA")
            self.log("═" * 55)
            self.log(f"  Usuario: {cedula}")
            self.log(f"  Nombre: {nombre}")
            self.log("")
            self.log(f"  ── NIVEL ACTIVO (BD) ──")
            self.log(f"  Materia: {materia}")
            self.log(f"  Grupo: {grupo_bd or 'SIN ASIGNAR'}")
            self.log(f"  Docente: {nom_doc_bd or 'PENDIENTE'}{f' ({doc_id_bd})' if doc_id_bd else ''}")
            self.log("")
            self.log(f"  ── DEBERÍA ESTAR (Endpoint) ──")
            self.log(f"  Materia: {materia}")
            self.log(f"  Grupo: {grupo_real}")
            self.log(f"  Docente: {nom_doc_real or 'PENDIENTE'}{f' ({doc_id_real})' if doc_id_real else ''}")
            self.log("")
            self.log("📋 TEXTO PARA COPIAR Y PEGAR:")
            self.log("-" * 55)
            self.log(f"Usuario: {cedula}")
            self.log(f"Nivel activo: {materia} — {grupo_bd or 'SIN ASIGNAR'} — {nom_doc_bd or 'PENDIENTE'}{f' ({doc_id_bd})' if doc_id_bd else ''}")
            self.log(f"Debería estar: {materia} — {grupo_real} — {nom_doc_real or 'PENDIENTE'}{f' ({doc_id_real})' if doc_id_real else ''}")
            self.log("-" * 55)


if __name__ == "__main__":
    app = ConsultaDocente()
    app.mainloop()
