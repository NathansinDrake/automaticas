import os
import threading
import csv
import customtkinter as ctk
from datetime import datetime
from tkinter import filedialog
from base_window import BaseWindow
from db import Database
from config import COLOR_CYAN, COLOR_CYAN_HOVER, COLOR_CONSOLE_CYAN, DIR_HISTORICO_MASIVO
from sql.queries import get_id_user, get_historico


class HistoricoMasivo(BaseWindow):
    APP_TITLE: str = "Hist\u00f3rico Masivo"
    WIDTH: int = 820
    HEIGHT: int = 720
    COLOR_BARRA: str = COLOR_CYAN
    COLOR_CONSOLE: str = COLOR_CONSOLE_CYAN
    CONSOLE_HEIGHT: int = 220

    def build_ui(self):
        self.build_header("📋 HIST\u00d3RICO MASIVO", COLOR_CYAN)

        frame = self.build_input_frame()

        ctk.CTkLabel(frame, text="Desde (AAAA-MM-DD HH:MM:SS):", font=ctk.CTkFont(family="Bahnschrift", size=13)).pack(pady=(14, 5))
        self.entry_fecha = ctk.CTkEntry(frame, placeholder_text="Ej: 2026-01-01 01:01:33.000", width=300, height=38, font=ctk.CTkFont(family="Consolas", size=13))
        self.entry_fecha.insert(0, "2026-01-01 01:01:33.000")
        self.entry_fecha.pack(pady=5)
        self.bind_enter(self.entry_fecha, self.seleccionar_archivo)

        ctk.CTkLabel(frame, text="Archivo TXT con c\u00e9dulas (una por l\u00ednea):", font=ctk.CTkFont(family="Bahnschrift", size=13)).pack(pady=(10, 5))

        self.btn_archivo = ctk.CTkButton(frame, text="📂 Seleccionar TXT", fg_color="#4B5563", command=self.seleccionar_archivo)
        self.btn_archivo.pack(pady=5)

        self.lbl_info_txt = ctk.CTkLabel(frame, text="", text_color="#94A3B8")
        self.lbl_info_txt.pack(pady=(0, 10))

        self.build_progress(self.COLOR_BARRA)
        self.build_console(self.COLOR_CONSOLE, self.CONSOLE_HEIGHT)

        self.build_action_buttons(
            texto_ejecutar="🚀 INICIAR HIST\u00d3RICO MASIVO",
            color_ejecutar=COLOR_CYAN,
            hover_ejecutar=COLOR_CYAN_HOVER,
            cmd_ejecutar=self.iniciar_consulta,
            cmd_cancelar=self.on_escape,
        )

        self.archivo_txt = ""
        self.focus_first(self.entry_fecha)

    def on_escape(self):
        if hasattr(self, 'btn_cancelar') and self.btn_cancelar.cget('state') == 'normal':
            self._cancelar = True
            self.log("🛑 Cancelando operaci\u00f3n...")

    def seleccionar_archivo(self):
        path = filedialog.askopenfilename(title="Seleccionar TXT con c\u00e9dulas", filetypes=[("Archivos de texto", "*.txt")])
        if path:
            self.archivo_txt = path
            basename = os.path.basename(path)
            self.btn_archivo.configure(text=f"\u2705 {basename}", fg_color="#059669")
            self.lbl_info_txt.configure(text=path)

    def iniciar_consulta(self):
        fecha = self.entry_fecha.get().strip()
        if not fecha:
            self.log("⚠️ Ingresa la fecha l\u00edmite.")
            return
        if not self.archivo_txt:
            self.log("📂 Selecciona un archivo TXT primero.")
            return

        self.disable_controls(disabled=True)
        self.clear_console()
        self._cancelar = False
        threading.Thread(target=self.proceso_consulta, args=(fecha,), daemon=True).start()

    def proceso_consulta(self, fecha: str):
        try:
            with open(self.archivo_txt, "r", encoding="utf-8") as f:
                cedulas = [line.strip() for line in f if line.strip()]
        except Exception as e:
            self.log(f"❌ Error al leer el TXT: {e}")
            self.reset_buttons()
            return

        if not cedulas:
            self.log("❌ El archivo est\u00e1 vac\u00edo.")
            self.reset_buttons()
            return

        self.log(f"📋 {len(cedulas)} c\u00e9dula(s) cargadas. Conectando a BD...")

        db = Database()
        try:
            headers = ["Actividad", "%", "Intentos", "Creado", "Actualizado", "Unidad", "Nivel"]
            resultado_por_cedula = {}
            sin_id_en_profile = []
            sin_historico = []
            total = len(cedulas)

            self.log(f"🔍 Buscando {total} c\u00e9dula(s)...\n")

            for i, cedula in enumerate(cedulas, 1):
                if self._cancelar:
                    self.log("🛑 Proceso cancelado.")
                    break

                self.update_progress(i, total)

                id_user = db.get_id_user(cedula)

                if not id_user:
                    sin_id_en_profile.append(cedula)
                    self.log(f"❌ C\u00e9dula {cedula} \u2192 NO EXISTE EN PROFILE")
                    continue

                rows = db.fetchall(get_historico(), (id_user, fecha))

                if rows:
                    resultado_por_cedula[cedula] = {"id_user": id_user, "rows": rows}
                    self.log(f"✅ C\u00e9dula {cedula} \u2192 id_user={id_user} ({len(rows)} registro(s))")
                else:
                    sin_historico.append((cedula, id_user))
                    self.log(f"⚠️ C\u00e9dula {cedula} \u2192 id_user={id_user} (SIN HIST\u00d3RICO)")

            self.log("")
            self.log("=" * 60)
            self.log(f"📊 CON DATOS: {len(resultado_por_cedula)}")
            self.log(f"⚠️ SIN HIST\u00d3RICO: {len(sin_historico)}")
            self.log(f"❌ NO EN PROFILE: {len(sin_id_en_profile)}")
            self.log("=" * 60)

            self._exportar_reporte(fecha, cedulas, resultado_por_cedula, sin_historico, sin_id_en_profile, headers)

            for cedula, data in resultado_por_cedula.items():
                self.log(f"\n📋 C\u00e9dula {cedula} (id_user={data['id_user']}, {len(data['rows'])} registro(s)):")
                for r in data['rows'][:8]:
                    self.log(f"  \u2022 {r[0][:48] or ''} | {r[1] or 0}% | {r[2] or 0} intento(s)")
                if len(data['rows']) > 8:
                    self.log(f"  ... y {len(data['rows']) - 8} m\u00e1s")

        except Exception as e:
            self.log(f"❌ ERROR DE BD: {str(e)}")
        finally:
            db.close()

        self.reset_buttons()

    def _exportar_reporte(self, fecha: str, cedulas: list, resultado_por_cedula: dict, sin_historico: list, sin_id_en_profile: list, headers: list):
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            dir_salida = os.path.join(DIR_HISTORICO_MASIVO, f"historico_masivo_{timestamp}")
            os.makedirs(dir_salida, exist_ok=True)

            ruta_csv = os.path.join(dir_salida, "historico_masivo.csv")
            with open(ruta_csv, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(["Cedula", "ID_User", "Actividad", "%", "Intentos", "Creado", "Actualizado", "Unidad", "Nivel"])
                for cedula in cedulas:
                    if cedula in resultado_por_cedula:
                        for r in resultado_por_cedula[cedula]["rows"]:
                            writer.writerow([cedula, resultado_por_cedula[cedula]["id_user"]] + list(r))
                    elif cedula in [x[0] for x in sin_historico]:
                        id_user = next(x[1] for x in sin_historico if x[0] == cedula)
                        writer.writerow([cedula, id_user, "SIN HISTORICO", "", "", "", "", ""])
                    else:
                        writer.writerow([cedula, "NO EXISTE", "", "", "", "", "", ""])
            self.log(f"📄 CSV: {ruta_csv}")
            self.log(f"📁 Carpeta: {os.path.abspath(dir_salida)}")
            self.log("✅ Reporte exportado.")

        except Exception as e:
            self.log(f"❌ Error al exportar: {e}")


if __name__ == "__main__":
    app = HistoricoMasivo()
    app.mainloop()
