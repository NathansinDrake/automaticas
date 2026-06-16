import os
import threading
import pandas as pd
from tkinter import messagebox
from utilidades import (
    leer_csv_seguro, seleccionar_multiples_carpetas,
    normalizar_columnas, COLUMNAS_EXCLUIDAS, PATHS
)
from base_window import BaseWindow

try:
    from mailer import enviar_reporte
except ImportError:
    enviar_reporte = None


class ReporteSoporteApp(BaseWindow):
    APP_TITLE = "Reporte Automático - Soporte Abblo"
    WIDTH = 550
    HEIGHT = 500
    COLOR_BARRA = "#07537E"
    COLOR_CONSOLE = "#22D3EE"

    def build_ui(self):
        self.build_header("📊 GENERADOR DE REPORTES", "#07537E")
        self.build_progress()
        self.build_console()
        self.build_action_buttons(
            texto_ejecutar="🚀 INICIAR PROCESO",
            color_ejecutar="#07537E",
            hover_ejecutar="#1481BB",
            cmd_ejecutar=self.iniciar_hilo,
            cmd_cancelar=self.on_escape,
        )

    def on_escape(self):
        if hasattr(self, 'btn_cancelar') and self.btn_cancelar.cget('state') == 'normal':
            self._cancelar = True
            self.log("🛑 Cancelación solicitada...")

    def iniciar_hilo(self):
        self._cancelar = False
        self.disable_controls(disabled=True)
        threading.Thread(target=self.procesar_datos, daemon=True).start()

    def procesar_datos(self):
        self.log("Seleccionando carpetas...")
        lista_csv = seleccionar_multiples_carpetas()

        if not lista_csv:
            self.log("❌ No se seleccionaron archivos.")
            self.reset_buttons()
            return

        dataframes = []
        total = len(lista_csv)

        for i, ruta in enumerate(lista_csv, 1):
            if self._cancelar:
                self.log("Proceso abortado por el usuario.")
                break

            self.update_progress(i, total)
            df = leer_csv_seguro(ruta)

            if df is not None:
                df = normalizar_columnas(df)
                df = df.drop(columns=COLUMNAS_EXCLUIDAS, errors="ignore")
                dataframes.append(df)
                self.log(f"Normalizado: {os.path.basename(ruta)}")

        if dataframes and not self._cancelar:
            df_final = pd.concat(dataframes, ignore_index=True)
            df_final.dropna(how="all", inplace=True)

            if not os.path.exists(PATHS["REPORTES_DIR"]):
                os.makedirs(PATHS["REPORTES_DIR"])

            output = os.path.join(PATHS["REPORTES_DIR"], "reporte_final.csv")
            df_final.to_csv(output, index=False, encoding="utf-8-sig")

            self.log(f"✅ Guardado en: {output}")
            self.log(f"👥 Total registros: {len(df_final)}")

            if messagebox.askyesno("Enviar Reporte", "¿Deseas enviar el reporte por correo?"):
                if enviar_reporte:
                    self.log("📧 Enviando correo...")
                    enviar_reporte(output, len(df_final))
                    self.log("✅ Correo enviado con éxito.")
                else:
                    self.log("⚠️ Módulo mailer no encontrado.")

        self.reset_buttons()


if __name__ == "__main__":
    app = ReporteSoporteApp()
    app.mainloop()
