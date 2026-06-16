import os
import threading
import requests
import psycopg2
import customtkinter as ctk
from tkinter import messagebox
from dotenv import load_dotenv
from base_window import BaseWindow

load_dotenv()

class BuscadorDB(BaseWindow):
    APP_TITLE = "Buscar Estudiante - BD + API"
    WIDTH = 750
    HEIGHT = 620
    COLOR_ACCENT = "#680148"
    COLOR_HOVER = "#7B0E59"
    COLOR_CONSOLE = "#D946EF"
    CONSOLE_HEIGHT = 200

    URL_ACADEMICO = "http://190.60.75.134/searches/abblo_academico_financiero.json"
    URL_DOCENTES = "http://190.60.75.134/searches/ingles_docente_grupo.json"

    def build_ui(self):
        self.build_header("🔍 BUSCAR ESTUDIANTE", "#680148")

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
        self.bind_enter(self.entry_cedula, self.ejecutar_consulta)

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
        self.bind_enter(self.entry_periodo, self.ejecutar_consulta)

        self.btn_ejecutar = ctk.CTkButton(
            self, text="🔍 EJECUTAR CONSULTA",
            fg_color=self.COLOR_ACCENT, hover_color=self.COLOR_HOVER,
            height=45, font=ctk.CTkFont(family="Bahnschrift", size=14, weight="bold"),
            command=self.ejecutar_consulta
        )
        self.btn_ejecutar.pack(pady=(10, 0))

        self.build_progress(self.COLOR_ACCENT)
        self.build_console(self.COLOR_CONSOLE, self.CONSOLE_HEIGHT)
        self.focus_first(self.entry_cedula)

    def ejecutar_consulta(self):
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

    def _parse_ext_group_id(self, raw):
        if not raw:
            return None, None
        parts = str(raw).split("-")
        id_code = parts[0] if parts else None
        group_name = parts[-1] if parts else None
        return id_code, group_name

    def proceso(self, cedula, periodo):
        self.log("🌐 Consultando endpoint acad\u00e9mico...")
        self.update_progress(1, 4)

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
        id_grupo_real = str(alumno.get("id_grupo") or "")
        grupo_real = alumno.get("num_grupo", "")
        materia = alumno.get("nom_materia", "")
        nombre = alumno.get("nombre_cliente", "")
        self.log(f"✅ Endpoint: {nombre} \u2014 {materia} \u2014 Grupo {grupo_real} (id_grupo={id_grupo_real})")

        self.log("🌐 Consultando endpoint de docentes...")
        data_docentes = self._get_json(
            self.URL_DOCENTES,
            {"periodos": periodo},
            "Error al consultar docentes"
        )

        self.update_progress(2, 4)

        docente_real = None
        if data_docentes and id_grupo_real:
            for d in data_docentes:
                if str(d.get("id_grupo") or "") == id_grupo_real:
                    docente_real = d
                    break

        self.log("🔍 Consultando BD para ver grupo asignado...")
        self.update_progress(3, 4)

        ext_group_id = None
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
                self.log(f"  id_user encontrado: {id_user}")
                cur.execute(
                    "SELECT ext_group_id FROM course_token "
                    "WHERE id_user = %s AND period = %s LIMIT 1;",
                    (id_user, periodo)
                )
                row_grupo = cur.fetchone()
                if row_grupo:
                    ext_group_id = str(row_grupo[0] or "")
                    self.log(f"  ext_group_id crudo: '{ext_group_id}'")
                else:
                    self.log("  Sin course_token para este id_user/periodo.")
            else:
                self.log("  No se encontr\u00f3 id_user en profile con esa c\u00e9dula.")
            cur.close()
            conn.close()
        except Exception as e:
            self.log(f"⚠️ Error en BD: {e}")

        id_grupo_bd, grupo_nombre_bd = self._parse_ext_group_id(ext_group_id)

        docente_bd = None
        if data_docentes and id_grupo_bd:
            for d in data_docentes:
                if str(d.get("id_grupo") or "") == id_grupo_bd:
                    docente_bd = d
                    break

        if ext_group_id:
            self.log(f"✅ BD: {ext_group_id}")
            self.log(f"  \u2192 id_grupo_bd={id_grupo_bd}, grupo_nombre={grupo_nombre_bd}")
            if docente_bd:
                self.log(f"  \u2192 Docente BD: {docente_bd.get('nom_docente', '')}")
            else:
                self.log(f"  \u2192 Docente BD no encontrado entre {len(data_docentes) if data_docentes else 0} registros")
        else:
            self.log("⚠️ BD: Sin ext_group_id en BD para este estudiante/periodo.")

        self.update_progress(4, 4)

        self._mostrar_resultado(
            cedula, nombre, materia,
            id_grupo_real, grupo_real, docente_real,
            id_grupo_bd, grupo_nombre_bd, docente_bd
        )

        self.reset_buttons()

    def _mostrar_resultado(self, cedula, nombre, materia,
                           id_grupo_real, grupo_real, docente_real,
                           id_grupo_bd, grupo_nombre_bd, docente_bd):
        nom_doc_real = docente_real.get("nom_docente", "") if docente_real else ""
        doc_id_real = docente_real.get("doc_docente", "") if docente_real else ""
        fec_fin_real = ""
        if docente_real:
            raw = docente_real.get("fec_fin") or ""
            fec_fin_real = raw[:10] if len(raw) >= 10 else raw

        nom_doc_bd = docente_bd.get("nom_docente", "") if docente_bd else ""
        doc_id_bd = docente_bd.get("doc_docente", "") if docente_bd else ""
        fec_fin_bd = ""
        if docente_bd:
            raw = docente_bd.get("fec_fin") or ""
            fec_fin_bd = raw[:10] if len(raw) >= 10 else raw

        coinciden = id_grupo_bd and id_grupo_real == id_grupo_bd

        self.log("")
        self.log("\u2550" * 55)

        if coinciden:
            self.log("          ✅ COINCIDEN")
            self.log("\u2550" * 55)
            self.log(f"  Usuario: {cedula}")
            self.log(f"  Nombre: {nombre}")
            self.log(f"  Materia: {materia}")
            self.log(f"  Grupo: {grupo_nombre_bd or grupo_real}")
            if nom_doc_real:
                self.log(f"  Docente: {nom_doc_real} {doc_id_real}")
            if fec_fin_real:
                self.log(f"  Fecha fin: {fec_fin_real}")
            self.log("")
            self.log("📋 TEXTO PARA COPIAR Y PEGAR:")
            self.log("-" * 55)
            self.log(f"Usuario: {cedula}")
            self.log(f"Nivel: {materia} \u2014 {grupo_nombre_bd or grupo_real} \u2014 {nom_doc_real or 'PENDIENTE'}{f' {doc_id_real}' if doc_id_real else ''}")
            if fec_fin_real:
                self.log(f"Fecha fin: {fec_fin_real}")
            self.log("-" * 55)
        else:
            self.log("          ❌ NO COINCIDEN")
            self.log("\u2550" * 55)
            self.log(f"  Usuario: {cedula}")
            self.log(f"  Nombre: {nombre}")
            self.log("")
            self.log("  \u2500\u2500 NIVEL ACTIVO (BD) \u2500\u2500")
            self.log(f"  Materia: {materia}")
            self.log(f"  Grupo: {grupo_nombre_bd or 'SIN ASIGNAR'}")
            self.log(f"  Docente: {nom_doc_bd or 'PENDIENTE'}{f' {doc_id_bd}' if doc_id_bd else ''}")
            if fec_fin_bd:
                self.log(f"  Fecha fin: {fec_fin_bd}")
            self.log("")
            self.log("  \u2500\u2500 DEBER\u00cdA ESTAR (Endpoint) \u2500\u2500")
            self.log(f"  Materia: {materia}")
            self.log(f"  Grupo: {grupo_real}")
            self.log(f"  Docente: {nom_doc_real or 'PENDIENTE'}{f' {doc_id_real}' if doc_id_real else ''}")
            if fec_fin_real:
                self.log(f"  Fecha fin: {fec_fin_real}")
            self.log("")
            self.log("📋 TEXTO PARA COPIAR Y PEGAR:")
            self.log("-" * 55)
            self.log(f"Usuario: {cedula}")
            self.log(f"Nivel activo: {materia} \u2014 {grupo_nombre_bd or 'SIN ASIGNAR'} \u2014 {nom_doc_bd or 'PENDIENTE'}{f' {doc_id_bd}' if doc_id_bd else ''}")
            self.log(f"Deber\u00eda estar: {materia} \u2014 {grupo_real} \u2014 {nom_doc_real or 'PENDIENTE'}{f' {doc_id_real}' if doc_id_real else ''}")
            self.log("-" * 55)
            self.after(0, lambda: messagebox.showwarning(
                "\u26a0\ufe0f Discrepancia detectada",
                f"Usuario: {cedula}\n"
                f"Nombre: {nombre}\n\n"
                f"BD: {grupo_nombre_bd or 'SIN ASIGNAR'} \u2014 {nom_doc_bd or 'PENDIENTE'}\n"
                f"Endpoint: {grupo_real} \u2014 {nom_doc_real or 'PENDIENTE'}"
            ))

if __name__ == "__main__":
    app = BuscadorDB()
    app.mainloop()
