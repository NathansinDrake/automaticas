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


class changeGroup(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Cambio de grupo")
        self.geometry("560x700")
        self.configure(fg_color="#0F172A")

        self.endpoint_base = os.getenv("API_ENDPOINT_CHANGE_GROUP", "").strip()
        self.token_access = os.getenv("API_TOKEN", "").strip()

        self.niveles = {
            "Nivel 1": 1,
            "Nivel 2": 2,
            "Nivel 3": 3,
            "Nivel 4": 4,
            "Nivel 5": 5,
            "Nivel 6": 6,
            "Nivel 7": 7,
            "Nivel 8": 8,
            "Nivel 9": 9,
            "Nivel 10": 10,
        }

        self.archivo_txt = None
        self._cancelar = False

        self.crear_interfaz()

    # ------------------------------------------------------------------ #
    #  INTERFAZ                                                            #
    # ------------------------------------------------------------------ #
    def crear_interfaz(self):
        ctk.CTkLabel(
            self,
            text="RESET FILE TOKEN",
            font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"),
            text_color="#F8FAFC",
        ).pack(pady=(25, 4))

        frame_inputs = ctk.CTkFrame(
            self,
            fg_color="#1E293B",
            corner_radius=15,
            border_width=1,
            border_color="#334155",
        )
        frame_inputs.pack(padx=30, pady=10, fill="both", expand=True)

        # Period
        ctk.CTkLabel(
            frame_inputs,
            text="Period:",
            font=ctk.CTkFont(family="Bahnschrift", size=14),
        ).pack(pady=(10, 2))

        self.period_entry = ctk.CTkEntry(
            frame_inputs,
            width=220,
            placeholder_text="Ej: 20261",
        )
        self.period_entry.insert(0, "20261")
        self.period_entry.pack(pady=5)

        ctk.CTkLabel(
            frame_inputs,
            text="ℹ️  Formato: año + semestre (20261 = 2026 semestre 1)",
            font=ctk.CTkFont(family="Bahnschrift", size=11),
            text_color="#64748B",
        ).pack()

        # Nivel / id_level_course
        ctk.CTkLabel(
            frame_inputs,
            text="Nivel (id_level_course):",
            font=ctk.CTkFont(family="Bahnschrift", size=14),
        ).pack(pady=(18, 2))

        self.nivel_var = ctk.StringVar(value="Nivel 1")
        self.nivel_menu = ctk.CTkOptionMenu(
            frame_inputs,
            variable=self.nivel_var,
            values=list(self.niveles.keys()),
            fg_color="#7C3AED",
            button_color="#6D28D9",
        )
        self.nivel_menu.pack(pady=5)

        ctk.CTkLabel(
            frame_inputs,
            text="Archivo con identification_numbers:",
            font=ctk.CTkFont(family="Bahnschrift", size=14),
        ).pack(pady=(18, 2))

        self.btn_archivo = ctk.CTkButton(
            frame_inputs,
            text="📂 Cargar identificaciones (.txt)",
            fg_color="#4B5563",
            hover_color="#374151",
            command=self.seleccionar_archivo,
        )
        self.btn_archivo.pack(pady=(8, 20))

        ctk.CTkLabel(
            frame_inputs,
            text="Vista previa del endpoint:",
            font=ctk.CTkFont(family="Bahnschrift", size=12),
            text_color="#94A3B8",
        ).pack(pady=(0, 4))

        self.preview_label = ctk.CTkLabel(
            frame_inputs,
            text=self._generar_preview("?"),
            font=ctk.CTkFont(family="Consolas", size=10),
            text_color="#38BDF8",
            wraplength=430,
        )
        self.preview_label.pack(pady=(0, 18))

        self.period_entry.bind("<KeyRelease>", lambda e: self._actualizar_preview())
        self.nivel_var.trace_add("write", lambda *a: self._actualizar_preview())

        self.progress_label = ctk.CTkLabel(
            self,
            text="",
            font=ctk.CTkFont(family="Consolas", size=11),
            text_color="#94A3B8",
        )
        self.progress_label.pack(anchor="w", padx=45)

        self.progress_bar = ctk.CTkProgressBar(self, width=470, height=10, progress_color="#7C3AED")
        self.progress_bar.set(0)
        self.progress_bar.pack(padx=20, pady=(2, 8))

        self.consola = ctk.CTkTextbox(
            self,
            height=100,
            fg_color="#020617",
            text_color="#38BDF8",
            font=ctk.CTkFont(family="Consolas", size=11),
        )
        self.consola.pack(padx=30, pady=(5, 10), fill="x")

        frame_botones = ctk.CTkFrame(self, fg_color="transparent")
        frame_botones.pack(pady=(0, 25))

        self.btn_ejecutar = ctk.CTkButton(
            frame_botones,
            text="Iniciar Cambio",
            height=45,
            font=ctk.CTkFont(family="Bahnschrift", size=15, weight="bold"),
            fg_color="#3A76ED",
            hover_color="#3A76ED",
            command=self.confirmar_y_ejecutar,
        )
        self.btn_ejecutar.pack(side="left", padx=(0, 10))

        self.btn_cancelar = ctk.CTkButton(
            frame_botones,
            text="✖ Cancelar",
            height=45,
            font=ctk.CTkFont(family="Bahnschrift", size=15, weight="bold"),
            fg_color="#DC2626",
            hover_color="#B91C1C",
            state="disabled",
            command=self.cancelar_proceso,
        )
        self.btn_cancelar.pack(side="left")

    def _generar_preview(self, identification_number):
        period = self.period_entry.get().strip() if hasattr(self, "period_entry") else "?"
        nivel_id = self.niveles.get(self.nivel_var.get(), "?") if hasattr(self, "nivel_var") else "?"
        base = self.endpoint_base or "<API_ENDPOINT_CHANGE_GROUP>"
        return f"{base}?identification_number={identification_number}&period={period}&id_level_course={nivel_id}"

    def _actualizar_preview(self):
        self.after(0, lambda: self.preview_label.configure(text=self._generar_preview("ID_USUARIO")))

    def log(self, mensaje):
        self.after(0, self._log_ui, mensaje)

    def _log_ui(self, mensaje):
        self.consola.insert("end", f"> {mensaje}\n")
        self.consola.see("end")

    def actualizar_progreso(self, actual, total):
        self.after(0, self._progreso_ui, actual, total)

    def _progreso_ui(self, actual, total):
        porcentaje = actual / total if total else 0
        self.progress_bar.set(porcentaje)
        self.progress_label.configure(
            text=f"Progreso: {actual}/{total}  ({porcentaje*100:.1f}%)"
        )

    def restablecer_boton(self):
        self.after(
            0,
            lambda: (
                self.btn_ejecutar.configure(state="normal", text="🔄 INICIAR RESET"),
                self.btn_cancelar.configure(state="disabled"),
                self.nivel_menu.configure(state="normal"),
            ),
        )

    def validar_period(self, period_str: str) -> bool:
        """Valida que el period tenga exactamente 5 dígitos numéricos."""
        return period_str.isdigit() and len(period_str) == 5

    def validar_env(self) -> bool:
        if not self.endpoint_base:
            messagebox.showerror(
                "Error de configuración",
                "API_ENDPOINT_CHANGE_GROUP no está definido o está vacío en el .env",
            )
            return False
        if not self.token_access:
            messagebox.showerror(
                "Error de configuración",
                "API_TOKEN no está definido o está vacío en el .env",
            )
            return False
        return True

    def seleccionar_archivo(self):
        path = filedialog.askopenfilename(
            title="Seleccionar TXT con identificaciones",
            filetypes=[("Archivos de texto", "*.txt")],
        )
        if path:
            self.archivo_txt = path
            self.btn_archivo.configure(
                text=f"✅ {os.path.basename(path)}", fg_color="#059669"
            )
            self.log(f"Archivo cargado: {os.path.basename(path)}")
            self._actualizar_preview()

    def cancelar_proceso(self):
        self._cancelar = True
        self.log("⚠️  Cancelación solicitada, esperando petición actual...")
        self.btn_cancelar.configure(state="disabled", text="Cancelando...")

    def confirmar_y_ejecutar(self):
        if not self.archivo_txt:
            messagebox.showwarning("Atención", "Selecciona el archivo TXT con los números de identificación.")
            return

        period = self.period_entry.get().strip()
        if not self.validar_period(period):
            messagebox.showerror(
                "Period inválido",
                f"'{period}' no es válido.\nDebe ser exactamente 5 dígitos. Ej: 20261",
            )
            return

        if not self.validar_env():
            return

        nivel_nombre = self.nivel_var.get()
        nivel_id = self.niveles[nivel_nombre]

        confirmacion = messagebox.askyesno(
            "Confirmar Reset",
            f"¿Confirmas el reset con estos parámetros?\n\n"
            f"  Period         : {period}\n"
            f"  Nivel          : {nivel_nombre} (id={nivel_id})\n"
            f"  Endpoint base  : {self.endpoint_base}\n\n"
            "Esta acción no se puede deshacer.",
        )
        if confirmacion:
            self._cancelar = False
            threading.Thread(target=self.proceso_reset, daemon=True).start()


    def proceso_reset(self):
        self.after(
            0,
            lambda: (
                self.btn_ejecutar.configure(state="disabled", text="PROCESANDO..."),
                self.btn_cancelar.configure(state="normal", text="✖ CANCELAR"),
                self.nivel_menu.configure(state="disabled"),
            ),
        )
        self.after(0, self.consola.delete, "1.0", "end")

        period = self.period_entry.get().strip()
        id_level_course = self.niveles[self.nivel_var.get()]
        headers = {"Authorization": f"Bearer {self.token_access}"}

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
            self.log(
                f"⚠️  {len(ids_invalidos)} línea(s) ignoradas (no son números): "
                f"{', '.join(ids_invalidos[:5])}{'...' if len(ids_invalidos) > 5 else ''}"
            )

        if not ids_validos:
            self.log("❌ No se encontraron números de identificación válidos.")
            self.restablecer_boton()
            return

        total = len(ids_validos)
        self.log(f"Iniciando reset de {total} usuarios — period={period}, nivel={id_level_course}\n")
        exitos, errores = 0, 0

        for i, identification_number in enumerate(ids_validos, start=1):

            if self._cancelar:
                self.log("\n🛑 Proceso cancelado por el usuario.")
                break

            params = {
                "identification_number": identification_number,
                "period": period,
                "id_level_course": id_level_course,
            }

            try:
                response = requests.get(
                    self.endpoint_base,
                    params=params,
                    headers=headers,
                    timeout=12,
                )
                status = response.status_code

                try:
                    info = response.json().get("message", "Respuesta recibida")
                except Exception:
                    info = response.text[:80]

                if status in [200, 201]:
                    self.log(f"ID {identification_number}: ✅ OK ({status}) — {info}")
                    exitos += 1
                else:
                    self.log(f"ID {identification_number}: ❌ ERROR {status} → {info}")
                    errores += 1

            except requests.exceptions.ConnectionError:
                self.log(f"ID {identification_number}: 🚫 Error de conexión (verifica internet o VPN)")
                errores += 1
            except requests.exceptions.Timeout:
                self.log(f"ID {identification_number}: ⏱️  Timeout — la API tardó más de 12 s")
                errores += 1
            except Exception as e:
                self.log(f"ID {identification_number}: ⚠️  Fallo inesperado: {str(e)[:60]}")
                errores += 1

            self.actualizar_progreso(i, total)
            time.sleep(0.5)

        resumen = f"\nRESUMEN: {exitos} exitosos / {errores} errores de {total} usuarios."
        self.log(resumen)
        self.after(
            0,
            lambda: messagebox.showinfo(
                "Reset Terminado",
                f"Proceso finalizado.\n\nExitosos : {exitos}\nFallidos  : {errores}\nTotal     : {total}",
            ),
        )
        self.restablecer_boton()


if __name__ == "__main__":
    app = changeGroup()
    app.mainloop()