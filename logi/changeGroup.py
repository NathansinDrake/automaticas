import customtkinter as ctk
from tkinter import filedialog, messagebox
import requests
import time
import os
import threading
from dotenv import load_dotenv

from utilidades import construir_consola, construir_progreso, construir_botones_accion

load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))

ctk.set_appearance_mode("dark")


class changeGroup(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Cambio de grupo")
        self.geometry("560x720")
        self.configure(fg_color="#0F172A")

        self.endpoint_base = os.getenv("API_ENDPOINT_CHANGE_GROUP", "").strip()
        self.token_access  = os.getenv("API_TOKEN_ABBLO", "").strip()

        self.niveles = {
            "Nivel 1": 1,  "Nivel 2": 2,  "Nivel 3": 3,
            "Nivel 4": 4,  "Nivel 5": 5,  "Nivel 6": 6,
            "Nivel 7": 7,  "Nivel 8": 8,  "Nivel 9": 9,  "Nivel 10": 10,
        }

        self.archivo_txt = None
        self._cancelar   = False

        self.crear_interfaz()

    def crear_interfaz(self):
        ctk.CTkLabel(self, text="CAMBIO DE GRUPO",
                     font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
                     text_color="#F8FAFC").pack(pady=(25, 4))

        frame_inputs = ctk.CTkFrame(self, fg_color="#1E293B", corner_radius=15,
                                    border_width=1, border_color="#334155")
        frame_inputs.pack(padx=30, pady=5, fill="both", expand=True)

        # Period
        ctk.CTkLabel(frame_inputs, text="Period:",
                     font=ctk.CTkFont(family="Bahnschrift", size=14)).pack(pady=(14, 2))
        self.period_entry = ctk.CTkEntry(frame_inputs, width=220, placeholder_text="Ej: 20261")
        self.period_entry.insert(0, "20261")
        self.period_entry.pack(pady=5)
        ctk.CTkLabel(frame_inputs, text="ℹ️  Formato: año + semestre (20261 = 2026 semestre 1)",
                     font=ctk.CTkFont(family="Bahnschrift", size=11),
                     text_color="#64748B").pack()

        # Nivel
        ctk.CTkLabel(frame_inputs, text="Nivel (id_level_course):",
                     font=ctk.CTkFont(family="Bahnschrift", size=14)).pack(pady=(16, 2))
        self.nivel_var  = ctk.StringVar(value="Nivel 1")
        self.nivel_menu = ctk.CTkOptionMenu(frame_inputs, variable=self.nivel_var,
                                            values=list(self.niveles.keys()),
                                            fg_color="#7C3AED", button_color="#6D28D9")
        self.nivel_menu.pack(pady=5)

        # Archivo
        ctk.CTkLabel(frame_inputs, text="Archivo con identification_numbers:",
                     font=ctk.CTkFont(family="Bahnschrift", size=14)).pack(pady=(16, 2))
        ctk.CTkLabel(frame_inputs, text="ℹ️  Un número de identificación por línea",
                     font=ctk.CTkFont(family="Bahnschrift", size=11),
                     text_color="#64748B").pack()
        self.btn_archivo = ctk.CTkButton(frame_inputs, text="📂 Cargar identificaciones (.txt)",
                                         fg_color="#4B5563", hover_color="#374151",
                                         command=self.seleccionar_archivo)
        self.btn_archivo.pack(pady=(8, 12))

        # Preview endpoint
        ctk.CTkLabel(frame_inputs, text="Vista previa del endpoint:",
                     font=ctk.CTkFont(family="Bahnschrift", size=12),
                     text_color="#94A3B8").pack(pady=(0, 4))
        self.preview_label = ctk.CTkLabel(frame_inputs, text=self._generar_preview("ID_USUARIO"),
                                          font=ctk.CTkFont(family="Consolas", size=10),
                                          text_color="#38BDF8", wraplength=460)
        self.preview_label.pack(pady=(0, 16))

        self.period_entry.bind("<KeyRelease>", lambda e: self._actualizar_preview())
        self.nivel_var.trace_add("write", lambda *a: self._actualizar_preview())

        # ── Widgets reutilizables desde utilidades ──────────────────────
        construir_progreso(self, color_barra="#7C3AED")
        construir_consola(self, color_texto="#38BDF8", alto=110)
        construir_botones_accion(
            self,
            texto_ejecutar = "🔄 Iniciar Cambio",
            color_ejecutar = "#3A76ED",
            hover_ejecutar = "#2563EB",
            cmd_ejecutar   = self.confirmar_y_ejecutar,
            cmd_cancelar   = self.cancelar_proceso,
        )

    # ------------------------------------------------------------------ #
    #  PREVIEW                                                             #
    # ------------------------------------------------------------------ #
    def _generar_preview(self, id_num):
        period   = self.period_entry.get().strip() if hasattr(self, "period_entry") else "?"
        nivel_id = self.niveles.get(self.nivel_var.get(), "?") if hasattr(self, "nivel_var") else "?"
        base     = self.endpoint_base or "<API_ENDPOINT_CHANGE_GROUP>"
        return f"{base}?identification_number={id_num}&period={period}&id_level_course={nivel_id}"

    def _actualizar_preview(self):
        self.after(0, lambda: self.preview_label.configure(
            text=self._generar_preview("ID_USUARIO")))

    # ------------------------------------------------------------------ #
    #  VALIDACIONES                                                        #
    # ------------------------------------------------------------------ #
    def validar_period(self, s: str) -> bool:
        return s.isdigit() and len(s) == 5

    def validar_env(self) -> bool:
        if not self.endpoint_base:
            messagebox.showerror("Error de configuración",
                                 "API_ENDPOINT_CHANGE_GROUP vacío en .env"); return False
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
            self.log(f"Archivo cargado: {os.path.basename(path)}") # type: ignore
            self._actualizar_preview()

    def cancelar_proceso(self):
        self._cancelar = True
        self.log("⚠️  Cancelación solicitada, esperando petición actual...") # type: ignore
        self.btn_cancelar.configure(state="disabled", text="Cancelando...") # type: ignore

    def confirmar_y_ejecutar(self):
        if not self.archivo_txt:
            messagebox.showwarning("Atención", "Selecciona el archivo TXT primero."); return
        period = self.period_entry.get().strip()
        if not self.validar_period(period):
            messagebox.showerror("Period inválido",
                                 f"'{period}' debe ser exactamente 5 dígitos. Ej: 20261"); return
        if not self.validar_env(): return
        nivel_nombre = self.nivel_var.get()
        nivel_id     = self.niveles[nivel_nombre]
        if messagebox.askyesno("Confirmar cambio",
                               f"¿Confirmas el cambio?\n\n"
                               f"  Period : {period}\n"
                               f"  Nivel  : {nivel_nombre} (id={nivel_id})\n\n"
                               "Esta acción no se puede deshacer."):
            self._cancelar = False
            threading.Thread(target=self.proceso_reset, daemon=True).start()

    # ------------------------------------------------------------------ #
    #  PROCESO PRINCIPAL                                                   #
    # ------------------------------------------------------------------ #
    def proceso_reset(self):
        self.after(0, lambda: (
            self.btn_ejecutar.configure(state="disabled", text="PROCESANDO..."), # type: ignore
            self.btn_cancelar.configure(state="normal", text="✖ CANCELAR"), # type: ignore
            self.nivel_menu.configure(state="disabled"),
        ))
        self.after(0, self.consola.delete, "1.0", "end") # type: ignore

        period          = self.period_entry.get().strip()
        id_level_course = self.niveles[self.nivel_var.get()]
        headers         = {"Authorization": f"Bearer {self.token_access}"}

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
            self.log("❌ No hay IDs válidos."); self.restablecer_boton(); return # type: ignore

        total = len(ids_validos)
        self.log(f"Iniciando proceso de {total} usuarios — period={period}, nivel={id_level_course}\n") # type: ignore
        exitos = errores = 0

        for i, uid in enumerate(ids_validos, start=1):
            if self._cancelar:
                self.log("\n🛑 Proceso cancelado."); break # type: ignore

            params = {"identification_number": uid, "period": period,
                      "id_level_course": id_level_course}
            try:
                r      = requests.get(self.endpoint_base, params=params,
                                      headers=headers, timeout=12)
                status = r.status_code
                try:    info = r.json().get("message", "Respuesta recibida")
                except: info = r.text[:80]

                if status in [200, 201]:
                    self.log(f"ID {uid}: ✅ OK ({status}) — {info}"); exitos += 1 # type: ignore
                else:
                    self.log(f"ID {uid}: ❌ ERROR {status} → {info}"); errores += 1 # type: ignore

            except requests.exceptions.ConnectionError:
                self.log(f"ID {uid}: 🚫 Error de conexión"); errores += 1 # type: ignore
            except requests.exceptions.Timeout:
                self.log(f"ID {uid}: ⏱️  Timeout"); errores += 1 # type: ignore
            except Exception as e:
                self.log(f"ID {uid}: ⚠️  {str(e)[:60]}"); errores += 1 # type: ignore

            self.actualizar_progreso(i, total) # type: ignore
            time.sleep(0.5)

        self.log(f"\nRESUMEN: {exitos} exitosos / {errores} errores de {total} usuarios.") # type: ignore
        self.after(0, lambda: messagebox.showinfo("Proceso Terminado",
                   f"Exitosos: {exitos}\nFallidos: {errores}\nTotal: {total}"))
        self.after(0, lambda: self.nivel_menu.configure(state="normal"))
        self.restablecer_boton() # type: ignore


if __name__ == "__main__":
    app = changeGroup()
    app.mainloop()
