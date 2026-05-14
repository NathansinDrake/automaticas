import os
import threading
import pandas as pd
from datetime import datetime
import customtkinter as ctk

from utilidades import (
    seleccionar_una_carpeta, 
    leer_csv_seguro, 
    centrar_ventana, 
    construir_consola, 
    construir_progreso,
    construir_botones_accion
)

class ContadorEstudiantes(ctk.CTkToplevel):
    def __init__(self, master=None):
        super().__init__(master)
        self.title("Contador de Estudiantes")
        self.ancho, self.alto = 550, 550
        centrar_ventana(self, self.ancho, self.alto)
        self.configure(fg_color="#0F172A")
        self.after(100, self.lift)

        self.label_titulo = ctk.CTkLabel(
            self, text="📈 CONTEO Y EXPORTACIÓN", 
            font=ctk.CTkFont(size=20, weight="bold"), 
            text_color="#CD7B1D"

        )
        self.label_titulo.pack(pady=(25, 15))

        construir_progreso(self, color_barra="#CD7B1D")
        construir_consola(self)
        construir_botones_accion(
            self, "📊 INICIAR Y GUARDAR", "#CD7B1D", "#B46912",
            self.iniciar_conteo, self.cancelar_operacion
        )

        self.detener = False
        self.resultados_data = []

    def cancelar_operacion(self):
        self.detener = True
        self.log("🛑 Deteniendo y guardando lo procesado...")

    def iniciar_conteo(self):
        self.btn_ejecutar.configure(state="disabled", text="PROCESANDO...")
        self.btn_cancelar.configure(state="normal")
        self.detener = False
        self.resultados_data = [] 

        threading.Thread(target=self.proceso_conteo, daemon=True).start()

    def proceso_conteo(self):

        archivos_csv = seleccionar_una_carpeta()

        if not archivos_csv:
            self.log("❌ No se seleccionó carpeta.")
            self.restablecer_boton()
            return

        total_archivos = len(archivos_csv)
        total_global = 0

        for i, ruta in enumerate(archivos_csv, 1):
            if self.detener: break
            self.actualizar_progreso(i, total_archivos)

            df = leer_csv_seguro(ruta)
            if df is not None:
                conteo = len(df)
                total_global += conteo
                nombre_f = os.path.basename(ruta)
                self.resultados_data.append({"Archivo": nombre_f, "Cantidad": conteo, "Ruta": ruta})
                self.log(f"📈 {nombre_f}: {conteo} alumnos.")

        if self.resultados_data:
            self.guardar_reporte(total_global)

        self.restablecer_boton()

    def guardar_reporte(self, total):

        try:
            output_dir = "resultados_conteo"
            if not os.path.exists(output_dir):
                os.makedirs(output_dir)
            self.log(f"\n\nTOTAL FINAL: {total}")
        except Exception as e:
            self.log(f"❌ Error al guardar CSV: {e}")

if __name__ == "__main__":
    app = ctk.CTk()
    app.withdraw()
    win = ContadorEstudiantes(app)
    app.mainloop() 