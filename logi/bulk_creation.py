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

        self.btn_archivo = ctk.CTkButton(self, text="📁 SELECCIONAR PLANTILLA CSV", 
                                         fg_color="#1E293B", hover_color="#334155",
                                         height=40, command=self.seleccionar_archivo)
        self.btn_archivo.pack(pady=15)

        self.lbl_archivo = ctk.CTkLabel(self, text="Ningún archivo seleccionado", text_color="#94A3B8")
        self.lbl_archivo.pack()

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
        def proceso_subida():
            load_dotenv()
            token = os.getenv('API_TOKEN_ABBLO')
            
            if not self.archivo_seleccionado or not token:
                self.log("ERROR: Falta archivo o TOKEN_API en .env")
                return

            self.log(f"🚀 Iniciando petición a: {self.url_endpoint}")
            headers = {'Authorization': f'Bearer {token.strip()}'}
            
            response = None
            try:
                with open(self.archivo_seleccionado, 'rb') as f:
                    files = {'file': f}
                    response = requests.request(
                        method="POST",
                        url=(self.url_endpoint or ""),
                        headers=headers, 
                        files=files,
                        timeout=60
                    )
            except Exception as e:
                self.log(f"⚠️ Error al conectar con el servidor: {str(e)}")
                return

            if response is not None:
                try:
                    res_data = response.json()
                except Exception:
                    res_data = response.text

                if response.status_code in [200, 201]:
                    self.log("✅ PROCESO FINALIZADO - DETALLE COMPLETO")
                    self.log("-" * 70)
                    
                    if isinstance(res_data, list):
                        self.log(f"📋 Registros detectados: {len(res_data)}")
                        self.log(f"{'EST':<4} | {'LÍNEA':<6} | {'DOCUMENTO':<15} | {'USER_ID':<8} | {'ACCIÓN'}")
                        self.log("-" * 70)
                        self.log(f"\n ")
                        
                        for item in res_data:
                            if isinstance(item, dict):
                                linea = item.get('line', '?')
                                num_doc = item.get('identification_number', 'N/A')
                                user_id = item.get('id_user', 'N/A')
                                ejecutado = item.get('executed', False)
                                accion = item.get('action', 'none').upper()
                                errores = item.get('error', [])
                                status = "OK " if ejecutado else "ERR"
                                user_display = str(user_id) if user_id else "-"
                                fila_log = f"{status:<4} | L:{linea:<4} | {num_doc:<15} | {user_display:<8} | {accion}"
                                self.log(fila_log)

                                if errores:
                                    if isinstance(errores, list):
                                        for err in errores:
                                            self.log(f"   ⚠️ ERROR: {err}")
                                    else:
                                        self.log(f"   ⚠️ ERROR: {errores}")
                    
                    elif isinstance(res_data, dict):
                        for k, v in res_data.items():
                            self.log(f"🔸 {k}: {v}")
                    
                    self.log("-" * 70)
                else:
                    self.log(f"❌ ERROR EN SERVIDOR ({response.status_code})")
                    self.log(f"Detalle: {str(res_data)[:200]}")

        import threading
        threading.Thread(target=proceso_subida, daemon=True).start()

if __name__ == "__main__":
    app = BulkCreationGUI()
    app.mainloop()