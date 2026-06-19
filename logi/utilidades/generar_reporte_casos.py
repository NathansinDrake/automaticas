import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import os
import csv
import threading
import customtkinter as ctk
from tkinter import filedialog
from datetime import datetime
from base_window import BaseWindow
from ui.themes import THEME_FUSHSIA

class GenerarReporteCasos(BaseWindow):
    APP_TITLE = "Generar Reporte de Casos"
    WIDTH = 650
    HEIGHT = 680
    THEME = THEME_FUSHSIA
    CONSOLE_HEIGHT = 200

    def build_ui(self):
        self.build_header("📋 GENERAR REPORTE DE CASOS")

        frame = self.build_input_frame()

        ctk.CTkLabel(
            frame, text="Selecciona el CSV con los casos:",
            font=ctk.CTkFont(family="Bahnschrift", size=13)
        ).pack(pady=(12, 5))

        self.btn_archivo = ctk.CTkButton(
            frame, text="📂 Seleccionar CSV",
            fg_color="#4B5563", command=self.seleccionar_csv,
            font=ctk.CTkFont(family="Bahnschrift", size=13),
            height=36
        )
        self.btn_archivo.pack(pady=5)

        self.lbl_archivo = ctk.CTkLabel(
            frame, text="", text_color="#94A3B8"
        )
        self.lbl_archivo.pack(pady=(0, 5))

        ctk.CTkLabel(
            frame, text="",
            font=ctk.CTkFont(size=6)
        ).pack()

        self.chk_solo_activo = ctk.CTkCheckBox(
            frame, text="Incluir solo casos con datos completos",
            font=ctk.CTkFont(family="Bahnschrift", size=12),
            fg_color="#B90F83", hover_color="#8E0061",
            onvalue=True, offvalue=False
        )
        self.chk_solo_activo.pack(pady=5)

        self.build_progress()
        self.build_console(alto=self.CONSOLE_HEIGHT)

        self.build_action_buttons(
            texto_ejecutar="🚀 GENERAR REPORTE",
            cmd_ejecutar=self.generar,
            cmd_cancelar=self.on_escape,
        )

        self.ruta_csv = None

    def seleccionar_csv(self):
        path = filedialog.askopenfilename(
            title="Seleccionar CSV de casos",
            filetypes=[("Archivos CSV", "*.csv")]
        )
        if path:
            self.ruta_csv = path
            self.btn_archivo.configure(text=f"✅ {os.path.basename(path)}", fg_color="#059669")
            self.lbl_archivo.configure(text=path)

    def generar(self):
        if not self.ruta_csv:
            self.log("📂 Selecciona un archivo CSV primero.")
            return

        self.disable_controls(disabled=True)
        self.clear_console()
        threading.Thread(target=self.procesar, daemon=True).start()

    def procesar(self):
        try:
            with open(self.ruta_csv, "r", encoding="utf-8-sig") as f:  # pyright: ignore[reportArgumentType, reportCallIssue]
                reader = csv.DictReader(f)
                filas = list(reader)

            if not filas:
                self.log("❌ El CSV está vacío.")
                self.reset_buttons()
                return

            solo_completos = self.chk_solo_activo.get()
            bloques = []
            contador = 0

            for i, row in enumerate(filas, 1):
                cedula = row.get("Cedula", "").strip()
                actual_nivel = row.get("Actual_Nivel", "").strip()
                actual_grupo = row.get("Actual_Grupo", "").strip()
                actual_docente = row.get("Actual_Docente", "").strip()
                correcto_nivel = row.get("Correcto_Nivel", "").strip()
                correcto_grupo = row.get("Correcto_Grupo", "").strip()
                correcto_docente = row.get("Correcto_Docente", "").strip()
                docente_id = row.get("Docente_ID", "").strip()

                if solo_completos and not (cedula and actual_nivel and correcto_nivel):
                    continue

                self.update_progress(i, len(filas))

                bloque = []
                bloque.append(f"Usuario: {cedula}")
                bloque.append(f"Actualmente: {actual_nivel} — {actual_grupo} — {actual_docente}")
                bloque.append(f"Debería estar: {correcto_nivel} — {correcto_grupo} — {correcto_docente}")
                if docente_id:
                    bloque.append(f"Docente ID: {docente_id}")
                bloques.append("\n".join(bloque))
                contador += 1

            if not bloques:
                self.log("❌ Ningún caso cumple los filtros.")
                self.reset_buttons()
                return

            self.log(f"✅ {contador} caso(s) procesado(s).\n")
            self.log("─── TEXTO PARA COPIAR Y PEGAR ───\n")

            for b in bloques:
                self.log(b)
                self.log("")

            self.log("─────────────────────────────────")

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            dir_salida = os.path.join(
                os.path.expanduser("~"), "Documents", "Documentacion",
                "Reportes_Abblo"
            )
            os.makedirs(dir_salida, exist_ok=True)
            ruta_txt = os.path.join(dir_salida, f"reporte_casos_{timestamp}.txt")

            with open(ruta_txt, "w", encoding="utf-8") as f:
                f.write("\n\n".join(bloques))

            self.log(f"📄 Exportado: {ruta_txt}")

        except Exception as e:
            self.log(f"❌ Error: {e}")

        self.reset_buttons()


if __name__ == "__main__":
    app = GenerarReporteCasos()
    app.mainloop()
