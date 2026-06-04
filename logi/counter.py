import os
import threading
import pandas as pd
from datetime import datetime
from utilidades import seleccionar_una_carpeta, leer_csv_seguro
from base_window import BaseWindow


class ContadorEstudiantes(BaseWindow):
    APP_TITLE = "Contador de Estudiantes"
    WIDTH = 650
    HEIGHT = 550
    COLOR_BARRA = "#CD7B1D"
    COLOR_CONSOLE = "#10B981"

    def build_ui(self):
        self.build_header("📈 CONTEO Y EXPORTACIÓN", "#CD7B1D")
        self.build_progress(self.COLOR_BARRA)
        self.build_console()
        self.build_action_buttons(
            texto_ejecutar="📊 INICIAR Y GUARDAR",
            color_ejecutar="#CD7B1D",
            hover_ejecutar="#B46912",
            cmd_ejecutar=self.iniciar_conteo,
            cmd_cancelar=self.on_escape,
        )
        self.resultados_data = []

    def on_escape(self):
        if hasattr(self, 'btn_cancelar') and self.btn_cancelar.cget('state') == 'normal':
            self._cancelar = True
            self.log("🛑 Deteniendo y guardando lo procesado...")

    def iniciar_conteo(self):
        self.disable_controls(disabled=True)
        self._cancelar = False
        self.resultados_data = []
        threading.Thread(target=self.proceso_conteo, daemon=True).start()

    def proceso_conteo(self):
        archivos_csv = seleccionar_una_carpeta()

        if not archivos_csv:
            self.log("❌ No se seleccionó carpeta.")
            self.reset_buttons()
            return

        total_archivos = len(archivos_csv)
        total_global = 0

        for i, ruta in enumerate(archivos_csv, 1):
            if self._cancelar:
                break
            self.update_progress(i, total_archivos)

            df = leer_csv_seguro(ruta)
            if df is not None:
                conteo = len(df)
                total_global += conteo
                nombre_f = os.path.basename(ruta)
                self.resultados_data.append({"Archivo": nombre_f, "Cantidad": conteo, "Ruta": ruta})
                self.log(f"📈 {nombre_f}: {conteo} alumnos.")

        if self.resultados_data:
            self.guardar_reporte(total_global)
        else:
            self.log("⚠️ No se encontraron datos para guardar.")

        self.reset_buttons()

    def guardar_reporte(self, total):
        try:
            output_dir = "C:/Users/parti/Documents/Documentacion/Conteos Estudiante/reporte 20261"
            if not os.path.exists(output_dir):
                os.makedirs(output_dir)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"conteo_alumnos_{timestamp}.xlsx"
            ruta_final = os.path.join(output_dir, filename)

            df_reporte = pd.DataFrame(self.resultados_data)
            total_row = pd.DataFrame([{"Archivo": "TOTAL GENERAL", "Cantidad": total, "Ruta": ""}])
            df_reporte = pd.concat([df_reporte, total_row], ignore_index=True)

            df_reporte.to_excel(ruta_final, index=False)
            self.log(f"💾 Reporte guardado: {ruta_final}")
            self.log(f"\n📊 TOTAL FINAL: {total}")
        except Exception as e:
            self.log(f"❌ Error al guardar reporte: {e}")


if __name__ == "__main__":
    app = ContadorEstudiantes()
    app.mainloop()
