import os
import threading
import csv
import customtkinter as ctk
import psycopg2
from datetime import datetime
from tkinter import filedialog
from dotenv import load_dotenv
from base_window import BaseWindow

load_dotenv()


class HistoricoMasivo(BaseWindow):
    APP_TITLE = "Histórico Masivo"
    WIDTH = 820
    HEIGHT = 720
    COLOR_BARRA = "#07537E"
    COLOR_CONSOLE = "#22D3EE"
    CONSOLE_HEIGHT = 220

    def build_ui(self):
        self.build_header("📋 HISTÓRICO MASIVO", "#07537E")

        frame = self.build_input_frame()

        ctk.CTkLabel(
            frame, text="Desde (AAAA-MM-DD HH:MM:SS):",
            font=ctk.CTkFont(family="Bahnschrift", size=13)
        ).pack(pady=(14, 5))
        self.entry_fecha = ctk.CTkEntry(
            frame, placeholder_text="Ej: 2026-01-01 01:01:33.000",
            width=300, height=38, font=ctk.CTkFont(family="Consolas", size=13)
        )
        self.entry_fecha.insert(0, "2026-01-01 01:01:33.000")
        self.entry_fecha.pack(pady=5)
        self.bind_enter(self.entry_fecha, self.seleccionar_archivo)

        ctk.CTkLabel(
            frame, text="Archivo TXT con cédulas (una por línea):",
            font=ctk.CTkFont(family="Bahnschrift", size=13)
        ).pack(pady=(10, 5))

        self.btn_archivo = ctk.CTkButton(
            frame, text="📂 Seleccionar TXT",
            fg_color="#4B5563", command=self.seleccionar_archivo
        )
        self.btn_archivo.pack(pady=5)

        self.lbl_info_txt = ctk.CTkLabel(
            frame, text="", text_color="#94A3B8"
        )
        self.lbl_info_txt.pack(pady=(0, 10))

        self.build_progress(self.COLOR_BARRA)
        self.build_console(self.COLOR_CONSOLE, self.CONSOLE_HEIGHT)

        self.build_action_buttons(
            texto_ejecutar="🚀 INICIAR HISTÓRICO MASIVO",
            color_ejecutar="#07537E",
            hover_ejecutar="#1481BB",
            cmd_ejecutar=self.iniciar_consulta,
            cmd_cancelar=self.on_escape,
        )

        self.archivo_txt = ""
        self.focus_first(self.entry_fecha)

    def on_escape(self):
        if hasattr(self, 'btn_cancelar') and self.btn_cancelar.cget('state') == 'normal':
            self._cancelar = True
            self.log("🛑 Cancelando operación...")

    def seleccionar_archivo(self):
        path = filedialog.askopenfilename(
            title="Seleccionar TXT con cédulas",
            filetypes=[("Archivos de texto", "*.txt")]
        )
        if path:
            self.archivo_txt = path
            basename = os.path.basename(path)
            self.btn_archivo.configure(text=f"✅ {basename}", fg_color="#059669")
            self.lbl_info_txt.configure(text=path)

    def iniciar_consulta(self):
        fecha = self.entry_fecha.get().strip()
        if not fecha:
            self.log("⚠️ Ingresa la fecha límite.")
            return
        if not self.archivo_txt:
            self.log("📂 Selecciona un archivo TXT primero.")
            return

        self.disable_controls(disabled=True)
        self.clear_console()
        self._cancelar = False
        threading.Thread(target=self.proceso_consulta, args=(fecha,), daemon=True).start()

    def proceso_consulta(self, fecha):
        try:
            with open(self.archivo_txt, "r", encoding="utf-8") as f:
                cedulas = [line.strip() for line in f if line.strip()]
        except Exception as e:
            self.log(f"❌ Error al leer el TXT: {e}")
            self.reset_buttons()
            return

        if not cedulas:
            self.log("❌ El archivo está vacío.")
            self.reset_buttons()
            return

        self.log(f"📋 {len(cedulas)} cédula(s) cargadas. Conectando a BD...")

        try:
            conn = psycopg2.connect(
                host=os.getenv('DB_HOST'),
                database=os.getenv('DB_NAME'),
                user=os.getenv('DB_USER'),
                password=os.getenv('DB_PASS'),
                port=os.getenv('DB_PORT')
            )
            cur = conn.cursor()

            query_historico = """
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
                ORDER BY unidad ASC, created_at DESC;
            """

            query_buscar_id = """
                SELECT id_user FROM profile WHERE identification_number = %s;
            """

            headers = ["Actividad", "%", "Intentos", "Creado", "Actualizado", "Unidad", "Nivel"]

            resultado_por_cedula = {}
            sin_id_en_profile = []
            sin_historico = []
            total = len(cedulas)

            self.log(f"🔍 Buscando {total} cédula(s)...\n")

            for i, cedula in enumerate(cedulas, 1):
                if self._cancelar:
                    self.log("🛑 Proceso cancelado.")
                    break

                self.update_progress(i, total)

                cur.execute(query_buscar_id, (cedula,))
                row_id = cur.fetchone()

                if not row_id:
                    sin_id_en_profile.append(cedula)
                    self.log(f"❌ Cédula {cedula} → NO EXISTE EN PROFILE")
                    continue

                id_user = row_id[0]

                cur.execute(query_historico, (id_user, fecha))
                rows = cur.fetchall()

                if rows:
                    resultado_por_cedula[cedula] = {"id_user": id_user, "rows": rows}
                    self.log(f"✅ Cédula {cedula} → id_user={id_user} ({len(rows)} registro(s))")
                else:
                    sin_historico.append((cedula, id_user))
                    self.log(f"⚠️ Cédula {cedula} → id_user={id_user} (SIN HISTÓRICO)")

            cur.close()
            conn.close()

            self.log("")
            self.log("=" * 60)
            self.log(f"📊 CON DATOS: {len(resultado_por_cedula)}")
            self.log(f"⚠️ SIN HISTÓRICO: {len(sin_historico)}")
            self.log(f"❌ NO EN PROFILE: {len(sin_id_en_profile)}")
            self.log("=" * 60)

            self._exportar_reporte(
                fecha, cedulas,
                resultado_por_cedula, sin_historico, sin_id_en_profile,
                headers
            )

            for cedula, data in resultado_por_cedula.items():
                self.log(f"\n📋 Cédula {cedula} (id_user={data['id_user']}, {len(data['rows'])} registro(s)):")
                for r in data['rows'][:8]:
                    self.log(f"  • {r[0][:48] or ''} | {r[1] or 0}% | {r[2] or 0} intento(s)")
                if len(data['rows']) > 8:
                    self.log(f"  ... y {len(data['rows']) - 8} más")

        except Exception as e:
            self.log(f"❌ ERROR DE BD: {str(e)}")

        self.reset_buttons()

    def _exportar_reporte(self, fecha, cedulas, resultado_por_cedula, sin_historico, sin_id_en_profile, headers):
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            dir_salida = os.path.join(
                os.path.expanduser("~"), "Documents", "Documentacion",
                "Historico Masivo", f"historico_masivo_{timestamp}"
            )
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
