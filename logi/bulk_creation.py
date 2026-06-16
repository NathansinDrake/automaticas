import os
import threading
import customtkinter as ctk
from tkinter import filedialog, messagebox
from api_client import ApiClient
from base_window import BaseWindow


class BulkCreationGUI(BaseWindow):
    APP_TITLE = "Carga Masiva Académica"
    WIDTH = 600
    HEIGHT = 550
    COLOR_BARRA = "#0C4A6E"
    COLOR_CONSOLE = "#22D3EE"

    def __init__(self):
        self.api = ApiClient("API_TOKEN_ABBLO", "URL_BULK_CREATION")
        self.archivo_seleccionado = None
        super().__init__()

    def build_ui(self):
        self.build_header("CARGA MASIVA (BODY CSV)", "#0C4A6E")

        ctk.CTkLabel(
            self, text="Token detectado en .env",
            text_color="#64748B", font=ctk.CTkFont(size=11)
        ).pack()

        self.btn_archivo = ctk.CTkButton(
            self, text="📁 SELECCIONAR PLANTILLA CSV",
            fg_color="#1E293B", hover_color="#334155",
            height=40, command=self.seleccionar_archivo
        )
        self.btn_archivo.pack(pady=15)

        self.lbl_archivo = ctk.CTkLabel(
            self, text="Ningún archivo seleccionado", text_color="#94A3B8"
        )
        self.lbl_archivo.pack()

        self.build_progress()
        self.build_console()
        self.build_action_buttons(
            texto_ejecutar="🚀 INICIAR CARGA",
            color_ejecutar="#0C4A6E",
            hover_ejecutar="#075985",
            cmd_ejecutar=self.confirmar_y_enviar,
            cmd_cancelar=self.on_escape,
        )

    def seleccionar_archivo(self):
        ruta = filedialog.askopenfilename(filetypes=[("Archivos CSV", "*.csv")])
        if ruta:
            self.archivo_seleccionado = ruta
            self.lbl_archivo.configure(
                text=f"✅ Listo: {os.path.basename(ruta)}", text_color="#10B981"
            )

    def on_escape(self):
        self._cancelar = True
        if hasattr(self, 'btn_cancelar') and self.btn_cancelar.cget('state') == 'normal':
            self.log("🛑 Cancelación solicitada...")

    def confirmar_y_enviar(self):
        if not self.archivo_seleccionado:
            messagebox.showwarning("Atención", "Selecciona el archivo CSV primero.")
            return
        msg = self.api.validar()
        if msg:
            messagebox.showerror("Error de configuración", msg)
            return
        self._cancelar = False
        threading.Thread(target=self.enviar_datos, daemon=True).start()

    def enviar_datos(self):
        self.disable_controls(disabled=True)
        self.clear_console()

        self.log(f"Iniciando petición a: {self.api.endpoint}")
        self.update_progress(0, 1)

        try:
            response = self.api.post_file(self.archivo_seleccionado)
        except Exception as e:
            self.log(f"⚠️ Error al conectar con el servidor: {str(e)}")
            self.reset_buttons()
            return

        if self._cancelar:
            self.log("🛑 Proceso cancelado.")
            self.reset_buttons()
            return

        self.update_progress(1, 1)

        if response is not None:
            res_data = self.api.parse_response(response)

            if self.api.is_ok(response.status_code):
                self.log("✅ PROCESO FINALIZADO - DETALLE COMPLETO")
                self.log("-" * 70)

                if isinstance(res_data, list):
                    registros = len(res_data)
                    self.log(f"📋 Registros detectados: {registros}")
                    self.log(f"{'EST':<4} | {'LÍNEA':<6} | {'DOCUMENTO':<15} | {'USER_ID':<8} | {'ACCIÓN'}")
                    self.log("-" * 70)

                    exitos = errores = 0
                    for item in res_data:
                        if isinstance(item, dict):
                            linea = item.get('line', '?')
                            num_doc = item.get('identification_number', 'N/A')
                            user_id = item.get('id_user', 'N/A')
                            ejecutado = item.get('executed', False)
                            accion = item.get('action', 'none').upper()
                            errores_lista = item.get('error', [])
                            status = "✅" if ejecutado else "❌"
                            if ejecutado:
                                exitos += 1
                            else:
                                errores += 1
                            fila_log = f"{status:<4} | L:{linea:<4} | {num_doc:<15} | {str(user_id):<8} | {accion}"
                            self.log(fila_log)

                            if errores_lista:
                                err_list = errores_lista if isinstance(errores_lista, list) else [errores_lista]
                                for err in err_list:
                                    self.log(f"   ⚠️ ERROR: {err}")

                    self.log("-" * 70)
                    self.log(f"\n📊 RESUMEN: {exitos} exitosos / {errores} errores de {registros} registros.")

                elif isinstance(res_data, dict):
                    for k, v in res_data.items():
                        self.log(f"🔸 {k}: {v}")

            else:
                self.log(f"❌ ERROR EN SERVIDOR ({response.status_code})")
                self.log(f"Detalle: {str(res_data)[:200]}")

        self.reset_buttons()


if __name__ == "__main__":
    app = BulkCreationGUI()
    app.mainloop()
