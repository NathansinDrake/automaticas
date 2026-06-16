import os
import threading
import requests
import customtkinter as ctk
from tkinter import filedialog, messagebox
from api_client import ApiClient
from base_window import BaseWindow


class BaseApiGUI(BaseWindow):
    APP_TITLE = "API Tool"
    WIDTH = 550
    HEIGHT = 720
    COLOR_ACCENT = "#3B82F6"
    COLOR_HOVER = "#2563EB"
    COLOR_BARRA = "#3B82F6"
    COLOR_CONSOLE = "#3B82F6"
    NIVELES_MAP = {}
    DELAY = 0.5
    API_TOKEN_VAR = ""
    API_ENDPOINT_VAR = ""

    def __init__(self):
        self.api = ApiClient(self.API_TOKEN_VAR, self.API_ENDPOINT_VAR)
        self.api.set_delay(self.DELAY)
        self.archivo_txt = None
        super().__init__()

    def build_ui(self):
        self.build_header(self.APP_TITLE.upper(), self.COLOR_ACCENT)
        self.frame_inputs = self.build_input_frame()
        self.build_api_fields()
        self.build_progress()
        self.build_console()
        self.build_action_buttons(
            texto_ejecutar="🚀 INICIAR",
            color_ejecutar=self.COLOR_ACCENT,
            hover_ejecutar=self.COLOR_HOVER,
            cmd_ejecutar=self.confirmar_y_ejecutar,
            cmd_cancelar=self.on_escape,
        )

    def build_api_fields(self):
        pass

    def build_nivel_selector(self, levels):
        self.niveles_map = levels
        self.nivel_var = ctk.StringVar(value=list(levels.keys())[0])
        ctk.CTkLabel(
            self.frame_inputs, text="Seleccionar Nivel:",
            font=ctk.CTkFont(family="Bahnschrift", size=13)
        ).pack(pady=(12, 4))
        self.nivel_menu = ctk.CTkOptionMenu(
            self.frame_inputs, variable=self.nivel_var,
            values=list(levels.keys()),
            fg_color=self.COLOR_ACCENT, button_color=self.COLOR_HOVER,
            font=ctk.CTkFont(family="Bahnschrift", size=13),
            height=36
        )
        self.nivel_menu.pack(pady=4)

    def build_file_picker(self):
        ctk.CTkLabel(
            self.frame_inputs, text="Archivo con identificaciones (.txt):",
            font=ctk.CTkFont(family="Bahnschrift", size=13)
        ).pack(pady=(12, 4))
        self.btn_archivo = ctk.CTkButton(
            self.frame_inputs, text="📂 Cargar IDs (.txt)",
            fg_color="#4B5563", command=self.seleccionar_archivo,
            font=ctk.CTkFont(family="Bahnschrift", size=13),
            height=36
        )
        self.btn_archivo.pack(pady=4)

    def seleccionar_archivo(self):
        path = filedialog.askopenfilename(
            title="Seleccionar TXT",
            filetypes=[("Archivos de texto", "*.txt")]
        )
        if path:
            self.archivo_txt = path
            self.btn_archivo.configure(text=f"✅ {os.path.basename(path)}", fg_color="#059669")
            self.log(f"Archivo listo: {os.path.basename(path)}")

    def on_escape(self):
        self._cancelar = True
        if hasattr(self, 'btn_cancelar') and self.btn_cancelar.cget('state') == 'normal':
            self.log("🛑 Cancelación solicitada, esperando petición actual...")
            self.btn_cancelar.configure(state="disabled", text="Cancelando...")

    def confirmar_y_ejecutar(self):
        if not self.archivo_txt:
            messagebox.showwarning("Atención", "Selecciona el archivo TXT primero.")
            return
        if not self.validar_campos():
            return
        if not self._validar_env():
            return
        if messagebox.askyesno("Confirmar", "¿Deseas iniciar el proceso?"):
            self._cancelar = False
            threading.Thread(target=self.proceso_principal, daemon=True).start()

    def validar_campos(self) -> bool:
        return True

    def _validar_env(self):
        msg = self.api.validar()
        if msg:
            messagebox.showerror("Error de configuración", msg)
            return False
        return True

    def get_metodo(self) -> str:
        return "POST"

    def get_payload(self, uid) -> dict:
        return {}

    def get_params(self, uid) -> dict:
        return {}

    def procesar_respuesta(self, uid, response):
        status = response.status_code
        try:
            info = response.json().get("message", "Respuesta recibida")
        except Exception:
            info = response.text[:80]
        if self.api.is_ok(status):
            self.log(f"ID {uid}: ✅ OK ({status}) — {info}")
            return True
        else:
            self.log(f"ID {uid}: ❌ ERROR {status} → {info}")
            return False

    def proceso_principal(self):
        self.disable_controls(disabled=True)
        self.clear_console()

        try:
            with open(self.archivo_txt or "", "r", encoding="utf-8") as f:
                lineas = [l.strip() for l in f if l.strip()]
        except Exception as e:
            self.log(f"Error al abrir el archivo: {e}")
            self.reset_buttons()
            return

        ids_validos = [l for l in lineas if l.isdigit()]
        ids_invalidos = [l for l in lineas if not l.isdigit()]

        if ids_invalidos:
            self.log(f"⚠️  {len(ids_invalidos)} línea(s) ignoradas: "
                     f"{', '.join(ids_invalidos[:5])}{'...' if len(ids_invalidos) > 5 else ''}")
        if not ids_validos:
            self.log("❌ No hay IDs válidos.")
            self.reset_buttons()
            return

        total = len(ids_validos)
        exitos = errores = 0

        for i, uid in enumerate(ids_validos, start=1):
            if self._cancelar:
                self.log("\n🛑 Proceso cancelado.")
                break

            try:
                if self.get_metodo() == "POST":
                    r = self.api.post_json(self.get_payload(uid))
                else:
                    r = self.api.get(params=self.get_params(uid))

                if self.procesar_respuesta(uid, r):
                    exitos += 1
                else:
                    errores += 1

            except requests.exceptions.ConnectionError:
                self.log(f"ID {uid}: 🚫 Error de conexión")
                errores += 1
            except requests.exceptions.Timeout:
                self.log(f"ID {uid}: ⏱️  Timeout")
                errores += 1
            except Exception as e:
                self.log(f"ID {uid}: ⚠️  {str(e)[:60]}")
                errores += 1

            self.update_progress(i, total)
            self.api.wait()

        self.log(f"\n📊 RESUMEN FINAL: {exitos} exitosos / {errores} errores de {total} IDs.")
        self.after(0, lambda: messagebox.showinfo(
            "Proceso Terminado",
            f"Exitosos: {exitos}\nFallidos: {errores}\nTotal: {total}"
        ))
        self.after(0, lambda: self.nivel_menu.configure(state="normal"))
        self.reset_buttons()
