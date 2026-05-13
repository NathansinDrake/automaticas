import customtkinter as ctk
import requests
import os
from tkinter import filedialog
from dotenv import load_dotenv
from utilidades import centrar_ventana, construir_consola

load_dotenv()

class BulkCreationGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Carga Masiva Académica")
        self.configure(fg_color="#0F172A")
        centrar_ventana(self, 600, 500)

        self.url_endpoint = os.getenv('URL_BULK_CREATION')
        self.archivo_seleccionado = None

        ctk.CTkLabel(self, text="CARGA MASIVA (BODY CSV)", 
                     font=("Bahnschrift", 18, "bold")).pack(pady=20)

        self.lbl_token = ctk.CTkLabel(self, text="Token detectado en .env", text_color="#64748B", font=("Segoe UI", 11))
        self.lbl_token.pack()

        # Botón para seleccionar CSV
        self.btn_archivo = ctk.CTkButton(self, text="📁 SELECCIONAR PLANTILLA CSV", 
                                         fg_color="#1E293B", hover_color="#334155",
                                         height=40, command=self.seleccionar_archivo)
        self.btn_archivo.pack(pady=15)

        self.lbl_archivo = ctk.CTkLabel(self, text="Ningún archivo seleccionado", text_color="#94A3B8")
        self.lbl_archivo.pack()

        # Botón Ejecutar
        self.btn_enviar = ctk.CTkButton(self, text="🚀 INICIAR CARGA", 
                                         fg_color="#21A62C", hover_color="#166534",
                                         height=50, font=("Bahnschrift", 15, "bold"),
                                         command=self.enviar_datos)
        self.btn_enviar.pack(pady=20)

        construir_consola(self, alto=150)

    def seleccionar_archivo(self):
        ruta = filedialog.askopenfilename(filetypes=[("Archivos CSV", "*.csv")])
        if ruta:
            self.archivo_seleccionado = ruta
            self.lbl_archivo.configure(text=f"Listo: {os.path.basename(ruta)}", text_color="#10B981")

    def enviar_datos(self):
        load_dotenv()
        token = os.getenv('API_TOKEN_ABBLO')
        
        if not self.archivo_seleccionado or not token:
            self.log("ERROR: Falta archivo o TOKEN_API en .env") # type: ignore
            return

        self.log(f"🚀 Iniciando petición a: {self.url_endpoint}") # type: ignore
        
        headers = {'Authorization': f'Bearer {token.strip()}'}
        try:
            with open(self.archivo_seleccionado, 'rb') as f:
                files = {'file': f}
                
                response = requests.request(
                    method="GET", 
                    url=self.url_endpoint,  # type: ignore
                    headers=headers, 
                    files=files,
                    timeout=60
                )

            try:
                res_data = response.json()
            except Exception:
                res_data = response.text
            if response.status_code in [200, 201]:
                self.log("✅ PROCESO FINALIZADO") # type: ignore
                self.log("-" * 60) # type: ignore
                
                if isinstance(res_data, list):
                    self.log(f"📋 Total registros en respuesta: {len(res_data)}") # type: ignore
                    for item in res_data:
                        if isinstance(item, dict):
                            linea = item.get('line', '?')
                            doc = item.get('identification_number', 'N/A')
                            ejecutado = item.get('executed', False)
                            accion = item.get('action', 'none')
                            errores = item.get('error', [])

                            status_icon = "✔️" if ejecutado else "❌"
                            
                            msg = f"{status_icon} L{linea} | Doc: {doc} | Acción: {accion}"
                            
                            if errores:
                                msg += f" | ⚠️ Errores: {', '.join(map(str, errores))}"
                            
                            self.log(msg) # type: ignore
                
                elif isinstance(res_data, dict):
                    self.log(f"💬 Resumen: {res_data.get('message', 'OK')}") # type: ignore
                else:
                    self.log(f"📄 Respuesta: {str(res_data)}") # type: ignore
                
                self.log("-" * 60) # pyright: ignore[reportAttributeAccessIssue]

            else:
                self.log(f"❌ ERROR EN SERVIDOR ({response.status_code})") # type: ignore
                self.log(f"Detalle: {str(res_data)[:200]}") # type: ignore # Mostramos el inicio del error

        except Exception as e:
            self.log(f"⚠️ Error Crítico: {str(e)}") # type: ignore

if __name__ == "__main__":
    app = BulkCreationGUI()
    app.mainloop()