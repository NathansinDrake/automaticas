import os
import threading
import pandas as pd
import customtkinter as ctk
from tkinter import messagebox
import warnings
from utilidades import seleccionar_un_archivo
from base_window import BaseWindow

warnings.filterwarnings("ignore")


class ComparadorGUI(BaseWindow):
    APP_TITLE = "Comparador de IDs"
    WIDTH = 650
    HEIGHT = 580
    COLOR_BARRA = "#CF6C09"
    COLOR_CONSOLE = "#FBBF24"

    def __init__(self):
        self.file_reporte = None
        self.file_lista = None
        super().__init__()

    def build_ui(self):
        self.build_header("🚀 COMPARADOR DE IDs", "#CF6C09")

        frame = self.build_input_frame()

        ctk.CTkLabel(
            frame, text="Reporte (xlsx/csv):",
            font=ctk.CTkFont(family="Bahnschrift", size=13)
        ).pack(pady=(15, 5))

        self.btn_reporte = ctk.CTkButton(
            frame, text="📂 Seleccionar Reporte",
            fg_color="#4B5563", command=self.seleccionar_reporte
        )
        self.btn_reporte.pack(pady=5)

        self.lbl_reporte = ctk.CTkLabel(frame, text="", text_color="#94A3B8")
        self.lbl_reporte.pack()

        ctk.CTkLabel(
            frame, text="Lista de IDs (txt):",
            font=ctk.CTkFont(family="Bahnschrift", size=13)
        ).pack(pady=(15, 5))

        self.btn_lista = ctk.CTkButton(
            frame, text="📂 Seleccionar Lista TXT",
            fg_color="#4B5563", command=self.seleccionar_lista
        )
        self.btn_lista.pack(pady=5)

        self.lbl_lista = ctk.CTkLabel(frame, text="", text_color="#94A3B8")
        self.lbl_lista.pack(pady=(0, 10))

        self.build_progress(self.COLOR_BARRA)
        self.build_console(self.COLOR_CONSOLE, 160)

        self.build_action_buttons(
            texto_ejecutar="🔍 COMPARAR",
            color_ejecutar="#CF6C09",
            hover_ejecutar="#E69407",
            cmd_ejecutar=self.iniciar_comparacion,
            cmd_cancelar=self.on_escape,
        )

    def seleccionar_reporte(self):
        ruta = seleccionar_un_archivo(
            "Selecciona el Reporte (Excel/CSV)",
            [("Archivos", "*.xlsx *.xls *.csv")]
        )
        if ruta:
            self.file_reporte = ruta
            self.btn_reporte.configure(text=f"✅ {os.path.basename(ruta)}", fg_color="#059669")
            self.lbl_reporte.configure(text=ruta)

    def seleccionar_lista(self):
        ruta = seleccionar_un_archivo(
            "Selecciona la Lista TXT",
            [("Archivos de texto", "*.txt")]
        )
        if ruta:
            self.file_lista = ruta
            self.btn_lista.configure(text=f"✅ {os.path.basename(ruta)}", fg_color="#059669")
            self.lbl_lista.configure(text=ruta)

    def on_escape(self):
        if hasattr(self, 'btn_cancelar') and self.btn_cancelar.cget('state') == 'normal':
            self._cancelar = True
            self.log("🛑 Cancelando operación...")

    def iniciar_comparacion(self):
        if not self.file_reporte or not self.file_lista:
            messagebox.showwarning("Atención", "Selecciona ambos archivos primero.")
            return

        self.disable_controls(disabled=True)
        self._cancelar = False
        threading.Thread(target=self.proceso_comparacion, daemon=True).start()

    def extraer_identificaciones_maestro(self, ruta):
        ext = os.path.splitext(ruta)[1].lower()
        try:
            if ext in ['.xlsx', '.xls']:
                df = pd.read_excel(ruta, header=None)
            else:
                df = pd.read_csv(ruta, sep=None, engine='python', header=None, encoding='latin-1')

            todo = df.astype(str).values.flatten()
            return {str(d).strip().replace('.0', '') for d in todo if d != 'nan'}
        except Exception as e:
            self.log(f"❌ Error procesando el archivo maestro: {e}")
            return set()

    def proceso_comparacion(self):
        self.log("⏳ Analizando estructura del reporte...")
        universo_maestro = self.extraer_identificaciones_maestro(self.file_reporte)

        if not universo_maestro:
            self.log("❌ No se pudo extraer información del maestro.")
            self.reset_buttons()
            return

        try:
            with open(self.file_lista, 'r', encoding='latin-1', errors='ignore') as f:
                ids_a_buscar = [line.strip() for line in f if line.strip()]
        except Exception as e:
            self.log(f"❌ Error leyendo el TXT: {e}")
            self.reset_buttons()
            return

        total = len(ids_a_buscar)
        self.log(f"Comparando {total} IDs contra el reporte...")

        encontrados = faltantes = 0

        self.log("-" * 65)
        self.log(f"{'IDENTIFICACIÓN':<30} | {'ESTADO EN REPORTE'}")
        self.log("-" * 65)

        for i, id_target in enumerate(ids_a_buscar, 1):
            if self._cancelar:
                self.log("🛑 Comparación cancelada.")
                break

            if id_target in universo_maestro:
                self.log(f"{id_target:<30} | ✅ ENCONTRADO")
                encontrados += 1
            else:
                self.log(f"{id_target:<30} | ❌ NO ESTÁ")
                faltantes += 1

            self.update_progress(i, total)

        self.log("-" * 65)
        self.log(f"📊 RESULTADO: {encontrados} encontrados | {faltantes} no aparecen.")
        self.log("-" * 65)
        self.reset_buttons()


if __name__ == "__main__":
    app = ComparadorGUI()
    app.mainloop()
