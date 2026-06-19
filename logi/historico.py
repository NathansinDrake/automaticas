import os
import threading
import csv
import customtkinter as ctk
from datetime import datetime
from base_window import BaseWindow
from db import Database
from config import (
    COLOR_FUSHSIA, COLOR_FUSHSIA_HOVER, COLOR_CONSOLE_FUSHSIA,
    DIR_HISTORICO,
)
from sql.queries import get_id_user, get_historico


class HistoricoEstudiante(BaseWindow):
    APP_TITLE: str = "Hist\u00f3rico del Estudiante"
    WIDTH: int = 820
    HEIGHT: int = 720
    COLOR_BARRA: str = COLOR_FUSHSIA
    COLOR_CONSOLE: str = COLOR_CONSOLE_FUSHSIA
    CONSOLE_HEIGHT: int = 260

    def build_ui(self):
        self.build_header("📋 HIST\u00d3RICO ACAD\u00c9MICO")

        frame = self.build_input_frame()

        ctk.CTkLabel(frame, text="C\u00e9dula del Estudiante:", font=ctk.CTkFont(family="Bahnschrift", size=14)).pack(pady=(15, 5))
        self.entry_id = ctk.CTkEntry(frame, placeholder_text="Ej: 1723456789", width=250, height=38, font=ctk.CTkFont(family="Consolas", size=14))
        self.entry_id.pack(pady=5)
        self.bind_enter(self.entry_id, self.ejecutar_consulta)

        ctk.CTkLabel(frame, text="Desde (AAAA-MM-DD HH:MM:SS):", font=ctk.CTkFont(family="Bahnschrift", size=13)).pack(pady=(10, 5))
        self.entry_fecha = ctk.CTkEntry(frame, placeholder_text="Ej: 2026-01-01 01:01:33.000", width=300, height=38, font=ctk.CTkFont(family="Consolas", size=13))
        self.entry_fecha.insert(0, "2026-01-01 01:01:33.000")
        self.entry_fecha.pack(pady=5)
        self.bind_enter(self.entry_fecha, self.ejecutar_consulta)

        self.build_progress(self.COLOR_BARRA)
        self.build_console(self.COLOR_CONSOLE, self.CONSOLE_HEIGHT)

        self.build_action_buttons(
            texto_ejecutar="🔍 CONSULTAR HIST\u00d3RICO",
            color_ejecutar=COLOR_FUSHSIA,
            hover_ejecutar=COLOR_FUSHSIA_HOVER,
            cmd_ejecutar=self.ejecutar_consulta,
            cmd_cancelar=self.on_escape,
        )

        self.focus_first(self.entry_id)
        self.resultados = []

    def on_escape(self):
        if hasattr(self, 'btn_cancelar') and self.btn_cancelar.cget('state') == 'normal':
            self._cancelar = True
            self.log("🛑 Cancelando operaci\u00f3n...")

    def ejecutar_consulta(self):
        cedula = self.entry_id.get().strip()
        fecha = self.entry_fecha.get().strip()

        if not cedula:
            self.log("⚠️ Ingresa la c\u00e9dula del estudiante.")
            return
        if not fecha:
            self.log("⚠️ Ingresa la fecha l\u00edmite.")
            return

        self.disable_controls(disabled=True)
        self.clear_console()
        self._cancelar = False
        self.resultados = []
        threading.Thread(target=self.proceso_consulta, args=(cedula, fecha), daemon=True).start()

    def proceso_consulta(self, cedula: str, fecha: str):
        self.log(f"🔍 Buscando c\u00e9dula {cedula} en BD...")
        self.update_progress(0, 1)

        db = Database()
        try:
            id_user = db.get_id_user(cedula)

            if not id_user:
                self.log(f"❌ La c\u00e9dula {cedula} no existe en profile.")
                self.reset_buttons()
                return

            self.log(f"✅ C\u00e9dula {cedula} \u2192 id_user={id_user}")

            rows = db.fetchall(get_historico(), (id_user, fecha))
            self.update_progress(1, 1)

            if not rows:
                self.log(f"❌ No se encontraron registros para la c\u00e9dula {cedula} (id_user={id_user}).")
                self.reset_buttons()
                return

            self.log(f"✅ {len(rows)} registro(s) encontrado(s). Exportando...")
            self.resultados = rows

            headers = ["Actividad", "%", "Intentos", "Creado", "Actualizado", "Unidad", "Nivel"]
            ancho_col = [54, 6, 8, 22, 22, 25, 8]

            self.log("-" * sum(ancho_col))
            cabecera = " | ".join(h.ljust(w) for h, w in zip(headers, ancho_col))
            self.log(cabecera)
            self.log("-" * sum(ancho_col))

            for r in rows:
                fila = [
                    str(r[0] or "")[:54],
                    f"{r[1] or 0}%",
                    str(r[2] or 0),
                    str(r[3])[:19] if r[3] else "",
                    str(r[4])[:19] if r[4] else "",
                    str(r[5] or "")[:25],
                    str(r[6] or ""),
                ]
                linea = " | ".join(f.ljust(w) for f, w in zip(fila, ancho_col))
                self.log(linea)

            self.log("-" * sum(ancho_col))
            self.log(f"📊 Total: {len(rows)} actividad(es).")

            self._exportar(cedula, id_user, rows, headers)

        except Exception as e:
            self.log(f"❌ ERROR DE BD: {str(e)}")
        finally:
            db.close()

        self.reset_buttons()

    def _exportar(self, cedula: str, id_user: str, rows: list, headers: list):
        try:
            os.makedirs(DIR_HISTORICO, exist_ok=True)
            dir_salida = os.path.join(DIR_HISTORICO, f"historial_{cedula}")
            os.makedirs(dir_salida, exist_ok=True)

            linea_sep = "-" * 80
            txt_rows = [
                linea_sep,
                f"HISTORICO ACADEMICO - Cedula: {cedula} | id_user: {id_user}",
                linea_sep,
                "",
            ]
            txt_rows.append(f"{'ACTIVIDAD':<54} | {'%':<6} | {'INTENTOS':<5} | {'CREADO':<20} | {'ACTUALIZADO':<20} | {'UNIDAD':<25} | {'NIVEL'}")
            txt_rows.append(linea_sep)
            for r in rows:
                txt_rows.append(f"{str(r[0] or ''):<54} | {r[1] or 0:<6} | {r[2] or 0:<5} | {str(r[3] or ''):<20} | {str(r[4] or ''):<20} | {str(r[5] or ''):<25} | {r[6] or ''}")
            txt_rows.append(linea_sep)
            txt_rows.append(f"TOTAL: {len(rows)} registro(s).")

            ruta_txt = os.path.join(dir_salida, f"{cedula}.txt")
            with open(ruta_txt, "w", encoding="utf-8") as f:
                f.write("\n".join(txt_rows))
            self.log(f"📄 TXT guardado: {ruta_txt}")

            ruta_csv = os.path.join(dir_salida, f"{cedula}.csv")
            with open(ruta_csv, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(headers)
                writer.writerows(rows)
            self.log(f"📄 CSV guardado: {ruta_csv}")

            self.log(f"📁 Carpeta: {os.path.abspath(dir_salida)}")
            self.log("✅ Exportaci\u00f3n completada.")

        except Exception as e:
            self.log(f"❌ Error al exportar: {e}")


if __name__ == "__main__":
    app = HistoricoEstudiante()
    app.mainloop()
