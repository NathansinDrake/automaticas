import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import os
import threading
import requests
import customtkinter as ctk
from api_client import ApiClient
from base_window import BaseWindow
from ui.themes import THEME_CYAN


class LoginAdminGUI(BaseWindow):
    APP_TITLE = "Autenticación - Administrador"
    WIDTH = 500
    HEIGHT = 520
    THEME = THEME_CYAN

    def __init__(self):
        self.api = ApiClient(None, "URL_AUTH_ADMIN")
        super().__init__()

    def build_ui(self):
        ctk.CTkLabel(
            self, text="🔐 INICIO DE SESIÓN ADMIN",
            font=ctk.CTkFont(family="Bahnschrift", size=18, weight="bold"),
            text_color="#F8FAFC"
        ).pack(pady=(25, 5))

        ctk.CTkLabel(
            self, text="Acceso exclusivo al ecosistema Abblo",
            font=ctk.CTkFont(family="Segoe UI", size=12),
            text_color="#64748B"
        ).pack(pady=(0, 20))

        ctk.CTkLabel(
            self, text="CORREO ELECTRÓNICO:",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color="#94A3B8"
        ).pack(anchor="w", padx=45)

        self.txt_usuario = ctk.CTkEntry(
            self, placeholder_text="ejemplo@abblo.com",
            height=40, fg_color="#1E293B", border_color="#334155"
        )
        self.txt_usuario.pack(fill="x", padx=40, pady=(5, 15))
        if os.getenv('EMAIL_ADMIN'):
            self.txt_usuario.insert(0, os.getenv('EMAIL_ADMIN'))

        ctk.CTkLabel(
            self, text="CONTRASEÑA:",
            font=ctk.CTkFont(family="Segoe UI", size=11, weight="bold"),
            text_color="#94A3B8"
        ).pack(anchor="w", padx=45)

        self.txt_password = ctk.CTkEntry(
            self, placeholder_text="contraseña del administrador",
            show="*", height=40, fg_color="#1E293B", border_color="#334155"
        )
        self.txt_password.insert(0, "Prueba2023$")
        self.txt_password.pack(fill="x", padx=40, pady=(5, 25))

        self.btn_login = ctk.CTkButton(
            self, text="INGRESAR AL SISTEMA",
            fg_color="#07537E", hover_color="#1481BB",
            height=45, font=ctk.CTkFont(family="Bahnschrift", size=14, weight="bold"),
            command=self.iniciar_peticion_login
        )
        self.btn_login.pack(fill="x", padx=40, pady=(0, 20))

        self.build_console(alto=130)
        self.bind_enter(self.txt_password, self.iniciar_peticion_login)

    def iniciar_peticion_login(self):
        threading.Thread(target=self.ejecutar_login, daemon=True).start()

    def ejecutar_login(self):
        usuario = self.txt_usuario.get().strip()
        password = self.txt_password.get().strip()

        if not usuario or not password:
            self.log("⚠️ ERROR: Por favor rellena todos los campos.")
            return

        if not self.api.endpoint:
            self.log("❌ ERROR: No se detectó 'URL_AUTH_ADMIN' en el archivo .env")
            return

        self.log("⏳ Verificando credenciales con el servidor...")
        self.btn_login.configure(state="disabled", text="VERIFICANDO...")

        payload = {"email": usuario, "password": password}

        try:
            response = self.api.post_json(
                payload,
                extra_headers={"Content-Type": "application/json"}
            )
            res_data = self.api.parse_response(response)

            if self.api.is_ok(response.status_code) and isinstance(res_data, dict):
                token = res_data.get('access_token')

                if token:
                    self.log("✅ AUTENTICACIÓN EXITOSA")
                    self.log("-" * 65)
                    self.log("🔑 ACCESS_TOKEN ENCONTRADO:")
                    self.log("")
                    self.log(f"{token}")
                    self.log("")
                    self.log("-" * 65)
                else:
                    self.log("⚠️ El servidor respondió OK, pero no se encontró 'access_token'.")
                    self.log(f"Estructura recibida: {res_data}")
            else:
                self.log(f"❌ ACCESO DENEGADO ({response.status_code})")
                if isinstance(res_data, dict) and "message" in res_data:
                    self.log(f"Motivo: {res_data['message']}")
                else:
                    self.log(f"Detalle: {str(response.text)[:150]}")

        except requests.exceptions.Timeout:
            self.log("⏱️ Error: Tiempo de espera agotado (Timeout).")
        except requests.exceptions.ConnectionError:
            self.log("🚫 Error: No se pudo establecer conexión.")
        except Exception as e:
            self.log(f"⚠️ Error inesperado: {str(e)}")

        self.btn_login.configure(state="normal", text="INGRESAR AL SISTEMA")


if __name__ == "__main__":
    app = LoginAdminGUI()
    app.mainloop()
