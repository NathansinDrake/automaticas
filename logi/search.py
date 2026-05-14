import os
import threading
import customtkinter as ctk
from utilidades import (
    seleccionar_una_carpeta, 
    leer_csv_seguro, 
    centrar_ventana, 
    construir_consola, 
    construir_progreso,
    construir_botones_accion
)

class BuscadorEstudiantes(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Buscador Visual de Estudiantes")
        self.ancho, self.alto = 820, 550
        centrar_ventana(self, self.ancho, self.alto)
        self.configure(fg_color="#0F172A")

        self.label_titulo = ctk.CTkLabel(
            self, text="👤 BUSCADOR DE ESTUDIANTES", 
            font=ctk.CTkFont(size=20, weight="bold"), text_color="#10B981"
        )
        self.label_titulo.pack(pady=(20, 10))

        self.entry_termino = ctk.CTkEntry(
            self, placeholder_text="Ingresa Nombre o ID...",
            width=400, height=40, font=ctk.CTkFont(size=14)
        )
        self.entry_termino.pack(pady=10)
        self.entry_termino.bind("<Return>", lambda e: self.iniciar_busqueda())

        construir_progreso(self, color_barra="#10B981")
        construir_consola(self)

        construir_botones_accion(
            self, "🔍 BUSCAR", "#10B981", "#059669",
            self.iniciar_busqueda, self.cancelar_busqueda
        )

        self.detener = False
        self.log("Listo para buscar. Selecciona una carpeta.")

    def cancelar_busqueda(self):
        self.detener = True
        self.log("🛑 Cancelando operación...")

    def iniciar_busqueda(self):
        termino = self.entry_termino.get().strip().lower()
        if not termino:
            self.log("⚠️ Escribe algo para buscar.")
            return

        self.btn_ejecutar.configure(state="disabled", text="BUSCANDO...")
        self.btn_cancelar.configure(state="normal")
        self.detener = False
        
        threading.Thread(target=self.proceso_busqueda, args=(termino,), daemon=True).start()

    def proceso_busqueda(self, termino):
        archivos_csv = seleccionar_una_carpeta()
        
        if not archivos_csv:
            self.log("❌ No se seleccionó carpeta o no hay CSVs.")
            self.restablecer_boton()
            return

        total = len(archivos_csv)
        encontrados = 0
        self.log(f"Iniciando búsqueda de '{termino}' en {total} archivos...")

        for i, ruta in enumerate(archivos_csv, 1):
            if self.detener: break
            
            self.actualizar_progreso(i, total)
            df = leer_csv_seguro(ruta)

            if df is not None:
                mask = df.apply(lambda row: row.astype(str).str.contains(termino, case=False).any(), axis=1)
                resultados = df[mask]

                if not resultados.empty:
                    encontrados += 1
                    nombre_archivo = os.path.basename(ruta)
                    ruta_completa = os.path.abspath(ruta)
                    
                    self.log(f"✅ ENCONTRADO en: {nombre_archivo}")
                    self.log(f"📍 Ruta: {ruta_completa}")
                    self.log(f"DATOS:\n{resultados.to_string(index=False)}\n" + "-"*30)

        if encontrados == 0 and not self.detener:
            self.log(f"❌ No se hallaron coincidencias para '{termino}'.")
        
        self.log("🏁 Búsqueda finalizada.")
        self.restablecer_boton()

if __name__ == "__main__":
    app = BuscadorEstudiantes()
    app.mainloop()