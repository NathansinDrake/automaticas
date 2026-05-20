import customtkinter as ctk
import requests
import os
import threading
from dotenv import load_dotenv
from utilidades import centrar_ventana, construir_consola

load_dotenv()

ctk.set_appearance_mode("dark")

class LoginAdminGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Autenticación - Administrador")
        self.configure(fg_color="#0F172A")
        
        centrar_ventana(self, 500, 550)

        self.url_auth = os.getenv('URL_AUTH_ADMIN', '').strip()

        ctk.CTkLabel(
            self, 
            text="🔐 INICIO DE SESIÓN ADMIN", 
            font=("Bahnschrift", 18, "bold"),
            text_color="#F8FAFC"
        ).pack(pady=(25, 5))

        ctk.CTkLabel(
            self, 
            text="Acceso exclusivo al ecosistema Abblo", 
            font=("Segoe UI", 12),
            text_color="#64748B"
        ).pack(pady=(0, 20))

        ctk.CTkLabel(self, text="CORREO ELECTRÓNICO:", font=("Segoe UI", 11, "bold"), text_color="#94A3B8").pack(anchor="w", padx=45)
        self.txt_usuario = ctk.CTkEntry(self, placeholder_text="ejemplo@abblo.com", height=40, fg_color="#1E293B", border_color="#334155")
        self.txt_usuario.pack(fill="x", padx=40, pady=(5, 15))
        
        if os.getenv('EMAIL_ADMIN'):
            self.txt_usuario.insert(0, os.getenv('EMAIL_ADMIN'))

        # Campo: Contraseña
        ctk.CTkLabel(self, text="CONTRASEÑA:", font=("Segoe UI", 11, "bold"), text_color="#94A3B8").pack(anchor="w", padx=45)
        self.txt_password = ctk.CTkEntry(self, placeholder_text="••••••••••••", show="*", height=40, fg_color="#1E293B", border_color="#334155")
        self.txt_password.pack(fill="x", padx=40, pady=(5, 25))
        
        if os.getenv('PASSWORD_ADMIN'):
            self.txt_password.insert(0, os.getenv('PASSWORD_ADMIN'))

        self.btn_login = ctk.CTkButton(
            self, 
            text="INGRESAR AL SISTEMA", 
            fg_color="#3B82F6", 
            hover_color="#2563EB",
            height=45, 
            font=("Bahnschrift", 14, "bold"),
            command=self.iniciar_peticion_login
        )
        self.btn_login.pack(fill="x", padx=40, pady=(0, 20))

        construir_consola(self, alto=130)

    def iniciar_peticion_login(self):
        threading.Thread(target=self.ejecutar_login, daemon=True).start()

    def ejecutar_login(self):
        usuario = self.txt_usuario.get().strip()
        password = self.txt_password.get().strip()

        if not usuario or not password:
            self.log("⚠️ ERROR: Por favor rellena todos los campos.")
            return

        if not self.url_auth:
            self.log("❌ ERROR: No se detectó 'URL_AUTH_ADMIN' en el archivo .env")
            return

        self.log("⏳ Verificando credenciales con el servidor...")
        self.btn_login.configure(state="disabled", text="VERIFICANDO...")


        payload = {
            "email": usuario,
            "password": password
        }

        try:
            response = requests.post(
                url=self.url_auth,
                json=payload,
                headers={"Content-Type": "application/json"},
                timeout=15
            )

            try:
                res_data = response.json()
            except Exception:
                res_data = {"respuesta_plana": response.text}

            if response.status_code in [200, 201]:
                self.log("✅ AUTENTICACIÓN EXITOSA - DATOS RECIBIDOS:")
                self.log("-" * 65)
                
                if isinstance(res_data, dict):
                    for clave, valor in res_data.items():
                        if isinstance(valor, dict):
                            self.log(f"📦 {clave}:")
                            for sub_k, sub_v in valor.items():
                                self.log(f"    🔸 {sub_k}: {sub_v}")
                        else:
                            self.log(f"🔹 {clave}: {valor}")
                else:
                    self.log(str(res_data))
                
                self.log("-" * 65)
                
            else:
                self.log(f"❌ ACCESO DENEGADO ({response.status_code})")
                if isinstance(res_data, dict) and "message" in res_data:
                    self.log(f"Motivo: {res_data['message']}")
                else:
                    self.log(f"Detalle: {str(res_data)[:150]}")

        except requests.exceptions.Timeout:
            self.log("⏱️ Error: Tiempo de espera agotado (Timeout).")
        except requests.exceptions.ConnectionError:
            self.log("🚫 Error: No se pudo establecer conexión con el servidor.")
        except Exception as e:
            self.log(f"⚠️ Error inesperado: {str(e)}")
        
        self.btn_login.configure(state="normal", text="INGRESAR AL SISTEMA")

if __name__ == "__main__":
    app = LoginAdminGUI()
    app.mainloop()