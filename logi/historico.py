import os
import threading
import csv
import customtkinter as ctk
import psycopg2
from datetime import datetime
from dotenv import load_dotenv
from base_window import BaseWindow

load_dotenv()


class HistoricoEstudiante(BaseWindow):
    APP_TITLE = "Histórico del Estudiante"
    WIDTH = 820
    HEIGHT = 720
    COLOR_BARRA = "#B90F83"
    COLOR_CONSOLE = "#D946EF"
    CONSOLE_HEIGHT = 260

    def build_ui(self):
        self.build_header("📋 HISTÓRICO ACADÉMICO")

        frame = self.build_input_frame()

        ctk.CTkLabel(
            frame, text="Cédula del Estudiante:",
            font=ctk.CTkFont(family="Bahnschrift", size=14)
        ).pack(pady=(15, 5))
        self.entry_id = ctk.CTkEntry(
            frame, placeholder_text="Ej: 1723456789",
            width=250, height=38, font=ctk.CTkFont(family="Consolas", size=14)
        )
        self.entry_id.pack(pady=5)
        self.bind_enter(self.entry_id, self.ejecutar_consulta)

        ctk.CTkLabel(
            frame, text="Desde (AAAA-MM-DD HH:MM:SS):",
            font=ctk.CTkFont(family="Bahnschrift", size=13)
        ).pack(pady=(10, 5))
        self.entry_fecha = ctk.CTkEntry(
            frame, placeholder_text="Ej: 2026-01-01 01:01:33.000",
            width=300, height=38, font=ctk.CTkFont(family="Consolas", size=13)
        )
        self.entry_fecha.insert(0, "2026-01-01 01:01:33.000")
        self.entry_fecha.pack(pady=5)
        self.bind_enter(self.entry_fecha, self.ejecutar_consulta)

        self.build_progress(self.COLOR_BARRA)
        self.build_console(self.COLOR_CONSOLE, self.CONSOLE_HEIGHT)

        self.build_action_buttons(
            texto_ejecutar="🔍 CONSULTAR HISTÓRICO",
            color_ejecutar="#B90F83",
            hover_ejecutar="#8E0061",
            cmd_ejecutar=self.ejecutar_consulta,
            cmd_cancelar=self.on_escape,
        )

        self.focus_first(self.entry_id)
        self.resultados = []

    def on_escape(self):
        if hasattr(self, 'btn_cancelar') and self.btn_cancelar.cget('state') == 'normal':
            self._cancelar = True
            self.log("🛑 Cancelando operación...")

    def ejecutar_consulta(self):
        cedula = self.entry_id.get().strip()
        fecha = self.entry_fecha.get().strip()

        if not cedula:
            self.log("⚠️ Ingresa la cédula del estudiante.")
            return
        if not fecha:
            self.log("⚠️ Ingresa la fecha límite.")
            return

        self.disable_controls(disabled=True)
        self.clear_console()
        self._cancelar = False
        self.resultados = []
        threading.Thread(target=self.proceso_consulta, args=(cedula, fecha), daemon=True).start()

    def proceso_consulta(self, cedula, fecha):
        self.log(f"🔍 Buscando cédula {cedula} en BD...")
        self.update_progress(0, 1)

        try:
            conn = psycopg2.connect(
                host=os.getenv('DB_HOST'),
                database=os.getenv('DB_NAME'),
                user=os.getenv('DB_USER'),
                password=os.getenv('DB_PASS'),
                port=os.getenv('DB_PORT')
            )
            cur = conn.cursor()

            cur.execute(
                "SELECT id_user FROM profile WHERE identification_number = %s;",
                (cedula,)
            )
            row_id = cur.fetchone()
            if not row_id:
                self.log(f"❌ La cédula {cedula} no existe en profile.")
                cur.close()
                conn.close()
                self.reset_buttons()
                return

            id_user = row_id[0]
            self.log(f"✅ Cédula {cedula} → id_user={id_user}")

            query = """
                SELECT * FROM (
                    SELECT
                        fa.title AS actividad,
                        ap.percentage AS porcentaje,
                        ap.attempt AS intentos,
                        ap.created_at,
                        ap.updated_at,
                        fu."name" AS unidad,
                        fl."name" AS nivel
                    FROM activity_percentage ap
                    LEFT JOIN group_activity ga ON ap.id_group_activity = ga.id
                    LEFT JOIN formulation_activity fa ON ga.id_activity = fa.id
                    LEFT JOIN formulation_lesson les ON fa.lesson_id = les.id
                    LEFT JOIN formulation_unit fu ON les.unit_id = fu.id
                    LEFT JOIN formulation_levelcourse fl ON fu.level_id = fl.id
                    WHERE ap.id_user = %s
                      AND ap.created_at >= %s
                ) AS datos_estudiante
                ORDER BY unidad ASC, created_at ASC;
            """

            cur.execute(query, (id_user, fecha))
            rows = cur.fetchall()

            cur.close()
            conn.close()

            self.update_progress(1, 1)

            if not rows:
                self.log(f"❌ No se encontraron registros para la cédula {cedula} (id_user={id_user}).")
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

        self.reset_buttons()

    def _exportar(self, cedula, id_user, rows, headers):
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            dir_salida = os.path.join(
                os.path.expanduser("~"), "Documents", "Documentacion",
                "Historico Estudiantes", f"historial_{cedula}"
            )
            os.makedirs(dir_salida, exist_ok=True)

            linea_sep = "-" * 80
            txt_rows = [linea_sep, f"HISTORICO ACADEMICO - Cedula: {cedula} | id_user: {id_user}", linea_sep, ""]
            txt_rows.append(f"{'ACTIVIDAD':<54} | {'%':<6} | {'INTENTOS':<5} | {'CREADO':<20} | {'ACTUALIZADO':<20} | {'UNIDAD':<25} | {'NIVEL'}")
            txt_rows.append(linea_sep)
            for r in rows:
                txt_rows.append(
                    f"{str(r[0] or ''):<54} | {r[1] or 0:<6} | {r[2] or 0:<5} | "
                    f"{str(r[3] or ''):<20} | {str(r[4] or ''):<20} | "
                    f"{str(r[5] or ''):<25} | {r[6] or ''}"
                )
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
            self.log("✅ Exportación completada.")

        except Exception as e:
            self.log(f"❌ Error al exportar: {e}")


if __name__ == "__main__":
    app = HistoricoEstudiante()
    app.mainloop()
