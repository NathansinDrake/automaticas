import os
import threading
import customtkinter as ctk
from tkinter import messagebox
from utilidades import (
    leer_csv_seguro, seleccionar_una_carpeta, COLUMNAS_EXCLUIDAS
)
from base_window import BaseWindow


class LimpiadorGUI(BaseWindow):
    APP_TITLE = "Limpiador de Columnas"
    WIDTH = 550
    HEIGHT = 480
    COLOR_BARRA = "#0C4A6E"
    COLOR_CONSOLE = "#22D3EE"

    def build_ui(self):
        self.build_header("🧹 LIMPIADOR DE COLUMNAS")

        ctk.CTkLabel(
            self, text=f"Elimina: {', '.join(COLUMNAS_EXCLUIDAS)}",
            font=ctk.CTkFont(family="Consolas", size=12),
            text_color="#F59E0B"
        ).pack(pady=(0, 15))

        ctk.CTkLabel(
            self, text="Selecciona una carpeta con archivos CSV para limpiar",
            font=ctk.CTkFont(size=12), text_color="#94A3B8"
        ).pack(pady=(5, 10))

        self.build_progress(self.COLOR_BARRA)
        self.build_console(self.COLOR_CONSOLE, 140)

        self.build_action_buttons(
            texto_ejecutar="🧹 INICIAR LIMPIEZA",
            color_ejecutar="#0C4A6E",
            hover_ejecutar="#075985",
            cmd_ejecutar=self.iniciar_limpieza,
            cmd_cancelar=self.on_escape,
        )

    def on_escape(self):
        if hasattr(self, 'btn_cancelar') and self.btn_cancelar.cget('state') == 'normal':
            self._cancelar = True
            self.log("🛑 Cancelando operación...")

    def iniciar_limpieza(self):
        archivos = seleccionar_una_carpeta()

        if not archivos:
            self.log("❌ No se seleccionaron archivos para limpiar.")
            return

        if not messagebox.askyesno(
            "Confirmar",
            f"Eliminar {', '.join(COLUMNAS_EXCLUIDAS)} en {len(archivos)} archivos?"
        ):
            self.log("⏭️ Operación cancelada por el usuario.")
            return

        self.disable_controls(disabled=True)
        self._cancelar = False
        threading.Thread(target=self.proceso_limpieza, args=(archivos,), daemon=True).start()

    def proceso_limpieza(self, archivos):
        total = len(archivos)
        exitos = 0

        for i, ruta in enumerate(archivos, 1):
            if self._cancelar:
                self.log("🛑 Proceso abortado por el usuario.")
                break

            self.update_progress(i, total)
            df = leer_csv_seguro(ruta)

            if df is not None:
                df.columns = df.columns.astype(str).str.strip().str.lower()
                df_limpio = df.drop(columns=COLUMNAS_EXCLUIDAS, errors="ignore")
                df_limpio.to_csv(ruta, index=False, encoding="utf-8")
                exitos += 1
                self.log(f"✅ Columnas eliminadas en: {os.path.basename(ruta)}")

        self.log(f"\n✨ Proceso finalizado. {exitos}/{total} archivos limpiados.")
        self.reset_buttons()


if __name__ == "__main__":
    app = LimpiadorGUI()
    app.mainloop()
