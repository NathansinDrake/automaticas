import customtkinter as ctk
from tkinter import filedialog, messagebox
import requests
import time
import os
import threading
from datetime import datetime
from dotenv import load_dotenv

load_dotenv()

ctk.set_appearance_mode("dark")


class UploaderGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Asignador de Actividades - Sistema Real")
        self.geometry("550x800")
        self.configure(fg_color="#0F172A")

        self.endpoint = os.getenv("API_ENDPOINT_CREATE_ATCTIVITY", "").strip()
        self.token_access = os.getenv("API_TOKEN", "").strip()

        self.levels = {
            "Nivel 1": 559,
            "Nivel 2": 560,
            "Nivel 3": 561,
            "Nivel 4": 562,
            "Nivel 5": 563,
            "Nivel 6": 564,
            "Nivel 7": 580,
            "Nivel 8": 780,
            "Nivel 9": 900,
            "Nivel 10": 803,
        }

        self.archivo_txt = None
        self._cancelar = False

        self.crear_interfaz()

    def crear_interfaz(self):
        ctk.CTkLabel(
            self,
            text="ASIGNACIÓN DE ACTIVIDADES API",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color="#F8FAFC",
        ).pack(pady=(25, 15))

        frame_inputs = ctk.CTkFrame(
            self,
            fg_color="#1E293B",
            corner_radius=15,
            border_width=1,
            border_color="#334155",
        )
        frame_inputs.pack(padx=40, pady=10, fill="both", expand=True)

        ctk.CTkLabel(
            frame_inputs,
            text="Seleccionar Nivel:",
            font=ctk.CTkFont(family="Bahnschrift", size=14),
        ).pack(pady=(15, 5))
        self.nivel_var = ctk.StringVar(value="Nivel 1")
        self.nivel_menu = ctk.CTkOptionMenu(
            frame_inputs,
            variable=self.nivel_var,
            values=list(self.levels.keys()),
            fg_color="#2563EB",
            button_color="#1D4ED8",
        )
        self.nivel_menu.pack(pady=5)

        ctk.CTkLabel(
            frame_inputs,
            text="Fecha Inicio (AAAA-MM-DD):",
            font=ctk.CTkFont(family="Bahnschrift", size=13),
        ).pack(pady=(10, 2))
        self.start_date_entry = ctk.CTkEntry(frame_inputs, width=200)
        self.start_date_entry.insert(0, "2026-01-01")
        self.start_date_entry.pack(pady=5)

        ctk.CTkLabel(
            frame_inputs,
            text="Fecha Final (AAAA-MM-DD):",
            font=ctk.CTkFont(family="Bahnschrift", size=13),
        ).pack(pady=(10, 2))
        self.final_date_entry = ctk.CTkEntry(frame_inputs, width=200)
        self.final_date_entry.insert(0, "2026-12-31")
        self.final_date_entry.pack(pady=5)

        self.btn_archivo = ctk.CTkButton(
            frame_inputs,
            text="📂 Cargar IDs (.txt)",
            fg_color="#4B5563",
            command=self.seleccionar_archivo,
        )
        self.btn_archivo.pack(pady=20)

        self.progress_label = ctk.CTkLabel(
            self,
            text="",
            font=ctk.CTkFont(family="Consolas", size=11),
            text_color="#94A3B8",
        )
        self.progress_label.pack(anchor="w", padx=45)

        self.progress_bar = ctk.CTkProgressBar(self, width=470, height=10)
        self.progress_bar.set(0)
        self.progress_bar.pack(padx=40, pady=(2, 8))

        ctk.CTkLabel(
            self,
            text="DETALLE DE LA OPERACIÓN:",
            font=ctk.CTkFont(size=11, weight="bold"),
            text_color="#94A3B8",
        ).pack(anchor="w", padx=45)
        self.consola = ctk.CTkTextbox(
            self,
            height=180,
            fg_color="#020617",
            text_color="#10B981",
            font=ctk.CTkFont(family="Consolas", size=11),
        )
        self.consola.pack(padx=40, pady=(5, 10), fill="x")

        frame_botones = ctk.CTkFrame(self, fg_color="transparent")
        frame_botones.pack(pady=(0, 25))

        self.btn_ejecutar = ctk.CTkButton(
            frame_botones,
            text="⚡ INICIAR CARGA EN SERVIDOR",
            height=45,
            font=ctk.CTkFont(family="Bahnschrift", size=15, weight="bold"),
            fg_color="#059669",
            hover_color="#047857",
            command=self.confirmar_y_ejecutar,
        )
        self.btn_ejecutar.pack(side="left", padx=(0, 10))

        self.btn_cancelar = ctk.CTkButton(
            frame_botones,
            text="✖ CANCELAR",
            height=45,
            font=ctk.CTkFont(family="Bahnschrift", size=15, weight="bold"),
            fg_color="#DC2626",
            hover_color="#B91C1C",
            state="disabled",
            command=self.cancelar_proceso,
        )
        self.btn_cancelar.pack(side="left")

    def log(self, mensaje):
        """Escribe en la consola de forma segura desde cualquier hilo."""
        self.after(0, self._log_ui, mensaje)

    def _log_ui(self, mensaje):
        self.consola.insert("end", f"> {mensaje}\n")
        self.consola.see("end")

    def actualizar_progreso(self, actual, total):
        """Actualiza barra y etiqueta de progreso desde cualquier hilo."""
        self.after(0, self._progreso_ui, actual, total)

    def _progreso_ui(self, actual, total):
        porcentaje = actual / total if total else 0
        self.progress_bar.set(porcentaje)
        self.progress_label.configure(
            text=f"Progreso: {actual}/{total}  ({porcentaje*100:.1f}%)"
        )

    def restablecer_boton(self):
        """Reactiva los controles. Siempre debe llamarse con self.after."""
        self.after(
            0,
            lambda: (
                self.btn_ejecutar.configure(
                    state="normal", text="⚡ INICIAR CARGA EN SERVIDOR"
                ),
                self.btn_cancelar.configure(state="disabled"),
                self.nivel_menu.configure(state="normal"),
            ),
        )

    def validar_fecha(self, fecha_str: str) -> bool:
        try:
            datetime.strptime(fecha_str.strip(), "%Y-%m-%d")
            return True
        except ValueError:
            return False

    def validar_env(self) -> bool:
        """Verifica que las variables de entorno estén presentes y no vacías."""
        if not self.endpoint:
            messagebox.showerror(
                "Error de configuración",
                "API_ENDPOINT no está definido o está vacío en el archivo .env",
            )
            return False
        if not self.token_access:
            messagebox.showerror(
                "Error de configuración",
                "API_TOKEN no está definido o está vacío en el archivo .env",
            )
            return False
        return True
    
    def seleccionar_archivo(self):
        path = filedialog.askopenfilename(
            title="Seleccionar TXT", filetypes=[("Archivos de texto", "*.txt")]
        )
        if path:
            self.archivo_txt = path
            self.btn_archivo.configure(
                text=f"✅ {os.path.basename(path)}", fg_color="#059669"
            )
            self.log(f"Archivo listo: {os.path.basename(path)}")

    def cancelar_proceso(self):
        self._cancelar = True
        self.log("⚠️  Cancelación solicitada, esperando petición actual...")
        self.btn_cancelar.configure(state="disabled", text="Cancelando...")

    def confirmar_y_ejecutar(self):
        if not self.archivo_txt:
            messagebox.showwarning("Atención", "Selecciona el archivo TXT con los IDs primero.")
            return

        if not self.validar_fecha(self.start_date_entry.get()):
            messagebox.showerror("Fecha inválida", "La fecha de inicio no tiene el formato AAAA-MM-DD.")
            return

        if not self.validar_fecha(self.final_date_entry.get()):
            messagebox.showerror("Fecha inválida", "La fecha final no tiene el formato AAAA-MM-DD.")
            return

        if not self.validar_env():
            return

        if messagebox.askyesno("Confirmar", "¿Deseas iniciar la carga real a la API?"):
            self._cancelar = False
            threading.Thread(target=self.proceso_carga_real, daemon=True).start()

    def proceso_carga_real(self):
        self.after(
            0,
            lambda: (
                self.btn_ejecutar.configure(state="disabled", text="CONECTANDO..."),
                self.btn_cancelar.configure(state="normal", text="✖ CANCELAR"),
                self.nivel_menu.configure(state="disabled"),
            ),
        )
        self.after(0, self.consola.delete, "1.0", "end")

        id_group = self.levels[self.nivel_var.get()]
        headers = {
            "Authorization": f"Bearer {self.token_access}",
            "Content-Type": "application/json",
        }

        try:
            with open(self.archivo_txt, "r", encoding="utf-8") as f: # type: ignore
                lineas = [line.strip() for line in f if line.strip()]
        except Exception as e:
            self.log(f"Error al abrir el archivo: {e}")
            self.restablecer_boton()
            return

        ids_validos = [l for l in lineas if l.isdigit()]
        ids_invalidos = [l for l in lineas if not l.isdigit()]

        if ids_invalidos:
            self.log(f"⚠️  {len(ids_invalidos)} línea(s) ignoradas (no son números): {', '.join(ids_invalidos[:5])}{'...' if len(ids_invalidos) > 5 else ''}")

        if not ids_validos:
            self.log("❌ No se encontraron IDs válidos en el archivo.")
            self.restablecer_boton()
            return

        total = len(ids_validos)
        self.log(f"Iniciando carga de {total} actividades al grupo '{self.nivel_var.get()}' (ID {id_group})...\n")
        exitos, errores = 0, 0

        for i, activity_id in enumerate(ids_validos, start=1):
            if self._cancelar:
                self.log("\n🛑 Proceso cancelado por el usuario.")
                break

            payload = {
                "id_group": id_group,
                "id_activity": int(activity_id),
                "start_date": self.start_date_entry.get().strip(),
                "final_date": self.final_date_entry.get().strip(),
            }

            try:
                response = requests.post(
                    self.endpoint, json=payload, headers=headers, timeout=12
                )
                status = response.status_code

                try:
                    info = response.json().get("message", "Respuesta recibida")
                except Exception:
                    info = response.text[:80]

                if status in [200, 201]:
                    self.log(f"ID {activity_id}: ✅ OK ({status}) — {info}")
                    exitos += 1
                else:
                    self.log(f"ID {activity_id}: ❌ ERROR {status} → {info}")
                    errores += 1

            except requests.exceptions.ConnectionError:
                self.log(f"ID {activity_id}: 🚫 Error de conexión (verifica internet o VPN)")
                errores += 1
            except requests.exceptions.Timeout:
                self.log(f"ID {activity_id}: ⏱️  Timeout — la API tardó más de 12 s")
                errores += 1
            except Exception as e:
                self.log(f"ID {activity_id}: ⚠️  Fallo inesperado: {str(e)[:60]}")
                errores += 1

            self.actualizar_progreso(i, total)
            time.sleep(0.6)

        resumen = f"\nRESUMEN FINAL: {exitos} exitosos / {errores} errores de {total} IDs."
        self.log(resumen)
        self.after(
            0,
            lambda: messagebox.showinfo(
                "Carga Terminada",
                f"Proceso finalizado.\n\nExitosos : {exitos}\nFallidos  : {errores}\nTotal     : {total}",
            ),
        )
        self.restablecer_boton()


if __name__ == "__main__":
    app = UploaderGUI()
    app.mainloop()