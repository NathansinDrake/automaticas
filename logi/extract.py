import os
import sys
import pandas as pd
import threading
import customtkinter as ctk
from tkinter import messagebox

sys.path.append(os.path.dirname(__file__))
from utilidades import (
    leer_csv_seguro, 
    seleccionar_multiples_carpetas, 
    centrar_ventana, 
    construir_consola, 
    construir_progreso, 
    construir_botones_accion
)
try:
    from mailer import enviar_reporte
except ImportError:
    enviar_reporte = None

class ReporteSoporteApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Reporte Automático - Soporte Abblo")
        self.configure(fg_color="#0F172A")
        centrar_ventana(self, 550, 500)

        # Header
        self.header = ctk.CTkLabel(
            self, text="📊 GENERADOR DE REPORTES",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color="#F8FAFC"
        )
        self.header.pack(pady=(20, 10))

        construir_progreso(self)
        construir_consola(self)
        construir_botones_accion(
            self, 
            texto_ejecutar="🚀 INICIAR PROCESO",
            color_ejecutar="#3B82F6",
            hover_ejecutar="#2563EB",
            cmd_ejecutar=self.iniciar_hilo,
            cmd_cancelar=self.cancelar_proceso
        )

        self.detener_proceso = False

    def log(self, msg):
        super().log(msg)

    def iniciar_hilo(self):
        self.detener_proceso = False
        self.btn_ejecutar.configure(state="disabled")
        self.btn_cancelar.configure(state="normal")
        hilo = threading.Thread(target=self.procesar_datos, daemon=True)
        hilo.start()

    def cancelar_proceso(self):
        self.detener_proceso = True
        self.log("🛑 Cancelación solicitada...")

    def procesar_datos(self):
        self.log("Seleccionando carpetas...")
        lista_csv = seleccionar_multiples_carpetas()

        if not lista_csv:
            self.log("❌ No se seleccionaron archivos.")
            self.restablecer_boton()
            return

        dataframes = []
        COLUMNAS_EXCLUIDAS = ["name", "llave", "Name", "Llave"]
        total = len(lista_csv)

        for i, ruta in enumerate(lista_csv, 1):
            if self.detener_proceso:
                self.log("Proceso abortado por el usuario.")
                break

            self.actualizar_progreso(i, total)
            df = leer_csv_seguro(ruta)
            
            if df is not None:
                # Normalización de columnas
                df.columns = [str(c).strip().lower() for c in df.columns]
                
                col_periodo = next((c for c in df.columns if 'period' in c or 'ciclo' in c), None)
                if col_periodo:
                    valores_periodo = df[col_periodo]
                    df = df.drop(columns=[c for c in df.columns if 'period' in c or 'ciclo' in c])
                    df.insert(0, 'period', valores_periodo)
                
                df = df.loc[:, ~df.columns.duplicated()]
                df = df.drop(columns=COLUMNAS_EXCLUIDAS, errors="ignore")
                
                dataframes.append(df)
                self.log(f"Normalizado: {os.path.basename(ruta)}")

        if dataframes and not self.detener_proceso:
            df_final = pd.concat(dataframes, ignore_index=True)
            df_final.dropna(how="all", inplace=True)
            
            # Guardar archivo
            ruta_dir = os.path.join(os.path.expanduser("~"), "Documents", "Documentacion", "Reportes_Abblo")
            if not os.path.exists(ruta_dir):
                os.makedirs(ruta_dir)
            
            output = os.path.join(ruta_dir, "reporte_final.csv")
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

        self.restablecer_boton()

if __name__ == "__main__":
    app = ReporteSoporteApp()
    app.mainloop()