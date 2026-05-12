import customtkinter as ctk
from tkinter import filedialog, messagebox
import requests
import time
import os
import threading
from datetime import datetime
from dotenv import load_dotenv

from utilidades import construir_consola, construir_progreso, construir_botones_accion

load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

ctk.set_appearance_mode("dark")


class UploaderGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Asignador de Actividades - Sistema Real")
        self.geometry("550x800")
        self.configure(fg_color="#0F172A")

        self.endpoint     = os.getenv("API_ENDPOINT_CREATE_ATCTIVITY", "").strip()
        self.token_access = os.getenv("API_TOKEN_PABBLO", "").strip()

        self.levels = {
            "Nivel 1": 559, "Nivel 2": 560, "Nivel 3": 561,
            "Nivel 4": 562, "Nivel 5": 563, "Nivel 6": 564,
            "Nivel 7": 580, "Nivel 8": 780, "Nivel 9": 900, "Nivel 10": 803,
        }

        self.archivo_txt = None
        self._cancelar   = False

        self.crear_interfaz()

    # ------------------------------------------------------------------ #
    #  INTERFAZ                                                            #
    # ------------------------------------------------------------------ #
    def crear_interfaz(self):
        ctk.CTkLabel(self, text="ASIGNACIÓN DE ACTIVIDADES API",
                     font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
                     text_color="#F8FAFC").pack(pady=(25, 15))

        frame_inputs = ctk.CTkFrame(self, fg_color="#1E293B", corner_radius=15,
                                    border_width=1, border_color="#334155")
        frame_inputs.pack(padx=40, pady=10, fill="both", expand=True)

        # Nivel
        ctk.CTkLabel(frame_inputs, text="Seleccionar Nivel:",
                     font=ctk.CTkFont(family="Bahnschrift", size=14)).pack(pady=(15, 5))
        self.nivel_var  = ctk.StringVar(value="Nivel 1")
        self.nivel_menu = ctk.CTkOptionMenu(frame_inputs, variable=self.nivel_var,
                                            values=list(self.levels.keys()),
                                            fg_color="#2563EB", button_color="#1D4ED8")
        self.nivel_menu.pack(pady=5)

        # Fechas
        ctk.CTkLabel(frame_inputs, text="Fecha Inicio (AAAA-MM-DD):",
                     font=ctk.CTkFont(family="Bahnschrift", size=13)).pack(pady=(10, 2))
        self.start_date_entry = ctk.CTkEntry(frame_inputs, width=200)
        self.start_date_entry.insert(0, "2026-01-01")
        self.start_date_entry.pack(pady=5)

        ctk.CTkLabel(frame_inputs, text="Fecha Final (AAAA-MM-DD):",
                     font=ctk.CTkFont(family="Bahnschrift", size=13)).pack(pady=(10, 2))
        self.final_date_entry = ctk.CTkEntry(frame_inputs, width=200)
        self.final_date_entry.insert(0, "2026-12-31")
        self.final_date_entry.pack(pady=5)

        # Botón archivo
        self.btn_archivo = ctk.CTkButton(frame_inputs, text="📂 Cargar IDs (.txt)",
                                         fg_color="#4B5563", command=self.seleccionar_archivo)
        self.btn_archivo.pack(pady=20)

        # ── Widgets reutilizables desde utilidades ──────────────────────
        construir_progreso(self, color_barra="#3B82F6")
        construir_consola(self, color_texto="#10B981", alto=180)
        construir_botones_accion(
            self,
            texto_ejecutar  = "⚡ INICIAR CARGA EN SERVIDOR",
            color_ejecutar  = "#059669",
            hover_ejecutar  = "#047857",
            cmd_ejecutar    = self.confirmar_y_ejecutar,
            cmd_cancelar    = self.cancelar_proceso,
        )

    # ------------------------------------------------------------------ #
    #  VALIDACIONES                                                        #
    # ------------------------------------------------------------------ #
    def validar_fecha(self, fecha_str: str) -> bool:
        try:
            datetime.strptime(fecha_str.strip(), "%Y-%m-%d"); return True
        except ValueError:
            return False

    def validar_env(self) -> bool:
        if not self.endpoint:
            messagebox.showerror("Error de configuración",
                                 "API_ENDPOINT_CREATE_ATCTIVITY vacío en .env"); return False
        if not self.token_access:
            messagebox.showerror("Error de configuración",
                                 "API_TOKEN vacío en .env"); return False
        return True

    # ------------------------------------------------------------------ #
    #  EVENTOS                                                             #
    # ------------------------------------------------------------------ #
    def seleccionar_archivo(self):
        path = filedialog.askopenfilename(title="Seleccionar TXT",
                                          filetypes=[("Archivos de texto", "*.txt")])
        if path:
            self.archivo_txt = path
            self.btn_archivo.configure(text=f"✅ {os.path.basename(path)}", fg_color="#059669")
            self.log(f"Archivo listo: {os.path.basename(path)}") # pyright: ignore[reportAttributeAccessIssue]

    def cancelar_proceso(self):
        self._cancelar = True
        self.log("⚠️  Cancelación solicitada, esperando petición actual...") # type: ignore
        self.btn_cancelar.configure(state="disabled", text="Cancelando...") # type: ignore

    def confirmar_y_ejecutar(self):
        if not self.archivo_txt:
            messagebox.showwarning("Atención", "Selecciona el archivo TXT primero."); return
        if not self.validar_fecha(self.start_date_entry.get()):
            messagebox.showerror("Fecha inválida", "Fecha inicio: formato AAAA-MM-DD."); return
        if not self.validar_fecha(self.final_date_entry.get()):
            messagebox.showerror("Fecha inválida", "Fecha final: formato AAAA-MM-DD."); return
        if not self.validar_env(): return
        if messagebox.askyesno("Confirmar", "¿Deseas iniciar la carga real a la API?"):
            self._cancelar = False
            threading.Thread(target=self.proceso_carga_real, daemon=True).start()

    # ------------------------------------------------------------------ #
    #  PROCESO PRINCIPAL                                                   #
    # ------------------------------------------------------------------ #
    def proceso_carga_real(self):
        self.after(0, lambda: (
            self.btn_ejecutar.configure(state="disabled", text="CONECTANDO..."), # type: ignore
            self.btn_cancelar.configure(state="normal", text="✖ CANCELAR"), # type: ignore
            self.nivel_menu.configure(state="disabled"),
        ))
        self.after(0, self.consola.delete, "1.0", "end") # type: ignore

        id_group = self.levels[self.nivel_var.get()]
        headers  = {"Authorization": f"Bearer {self.token_access}",
                    "Content-Type": "application/json"}

        try:
            with open(self.archivo_txt, "r", encoding="utf-8") as f: # type: ignore
                lineas = [l.strip() for l in f if l.strip()]
        except Exception as e:
            self.log(f"Error al abrir el archivo: {e}"); self.restablecer_boton(); return # type: ignore

        ids_validos   = [l for l in lineas if l.isdigit()]
        ids_invalidos = [l for l in lineas if not l.isdigit()]

        if ids_invalidos:
            self.log(f"⚠️  {len(ids_invalidos)} línea(s) ignoradas: " # type: ignore
                     f"{', '.join(ids_invalidos[:5])}{'...' if len(ids_invalidos) > 5 else ''}")
        if not ids_validos:
            self.log("❌ No se encontraron IDs válidos."); self.restablecer_boton(); return # type: ignore

        total = len(ids_validos)
        self.log(f"Iniciando carga de {total} actividades — '{self.nivel_var.get()}' (ID {id_group})\n") # type: ignore
        exitos = errores = 0

        for i, activity_id in enumerate(ids_validos, start=1):
            if self._cancelar:
                self.log("\n🛑 Proceso cancelado."); break # type: ignore

            payload = {
                "id_group":    id_group,
                "id_activity": int(activity_id),
                "start_date":  self.start_date_entry.get().strip(),
                "final_date":  self.final_date_entry.get().strip(),
            }
            try:
                r      = requests.post(self.endpoint, json=payload, headers=headers, timeout=12)
                status = r.status_code
                try:    info = r.json().get("message", "Respuesta recibida")
                except: info = r.text[:80]

                if status in [200, 201]:
                    self.log(f"ID {activity_id}: ✅ OK ({status}) — {info}"); exitos += 1 # type: ignore
                else:
                    self.log(f"ID {activity_id}: ❌ ERROR {status} → {info}"); errores += 1 # type: ignore

            except requests.exceptions.ConnectionError:
                self.log(f"ID {activity_id}: 🚫 Error de conexión"); errores += 1 # type: ignore
            except requests.exceptions.Timeout:
                self.log(f"ID {activity_id}: ⏱️  Timeout"); errores += 1 # type: ignore
            except Exception as e:
                self.log(f"ID {activity_id}: ⚠️  {str(e)[:60]}"); errores += 1 # type: ignore

            self.actualizar_progreso(i, total) # type: ignore
            time.sleep(0.6)

        self.log(f"\nRESUMEN FINAL: {exitos} exitosos / {errores} errores de {total} IDs.") # type: ignore
        self.after(0, lambda: messagebox.showinfo("Carga Terminada",
                   f"Exitosos: {exitos}\nFallidos: {errores}\nTotal: {total}"))
        self.after(0, lambda: self.nivel_menu.configure(state="normal"))
        self.restablecer_boton() # type: ignore


if __name__ == "__main__":
    app = UploaderGUI()
    app.mainloop()
