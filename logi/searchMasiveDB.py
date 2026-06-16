import os
import threading
import psycopg2
from datetime import datetime
from tkinter import filedialog
from dotenv import load_dotenv
import customtkinter as ctk
from base_window import BaseWindow

load_dotenv()


class RastreoMasivoDB(BaseWindow):
    APP_TITLE = "Rastreo Masivo en BD"
    WIDTH = 820
    HEIGHT = 720
    COLOR_BARRA = "#07537E"
    COLOR_CONSOLE = "#22D3EE"
    CONSOLE_HEIGHT = 240

    def build_ui(self):
        self.build_header("🔍 RASTREO MASIVO BD", "#07537E")

        frame = self.build_input_frame()

        ctk.CTkLabel(
            frame, text="Periodo:",
            font=ctk.CTkFont(family="Bahnschrift", size=14)
        ).pack(pady=(14, 2))
        self.entry_periodo = ctk.CTkEntry(
            frame, width=220, placeholder_text="Ej: 20261"
        )
        self.entry_periodo.insert(0, "20261")
        self.entry_periodo.pack(pady=(0, 5))
        self.bind_enter(self.entry_periodo, self.seleccionar_archivo)

        ctk.CTkLabel(
            frame, text="Archivo TXT con IDs (uno por línea):",
            font=ctk.CTkFont(family="Bahnschrift", size=13)
        ).pack(pady=(10, 5))

        self.btn_archivo = ctk.CTkButton(
            frame, text="📂 Seleccionar TXT",
            fg_color="#4B5563", command=self.seleccionar_archivo
        )
        self.btn_archivo.pack(pady=5)

        self.lbl_archivo = ctk.CTkLabel(
            frame, text="", text_color="#94A3B8"
        )
        self.lbl_archivo.pack(pady=(0, 10))

        self.build_progress(self.COLOR_BARRA)
        self.build_console(self.COLOR_CONSOLE, self.CONSOLE_HEIGHT)

        self.build_action_buttons(
            texto_ejecutar="🚀 INICIAR RASTREO",
            color_ejecutar="#07537E",
            hover_ejecutar="#1481BB",
            cmd_ejecutar=self.iniciar_rastreo,
            cmd_cancelar=self.on_escape,
        )

        self.archivo_txt = ""
        self.focus_first(self.entry_periodo)

    def on_escape(self):
        if hasattr(self, 'btn_cancelar') and self.btn_cancelar.cget('state') == 'normal':
            self._cancelar = True
            self.log("🛑 Cancelando operación...")

    def seleccionar_archivo(self):
        path = filedialog.askopenfilename(
            title="Seleccionar TXT con IDs",
            filetypes=[("Archivos de texto", "*.txt")]
        )
        if path:
            self.archivo_txt = path
            self.btn_archivo.configure(text=f"✅ {os.path.basename(path)}", fg_color="#059669")
            self.lbl_archivo.configure(text=path)

    def iniciar_rastreo(self):
        periodo = self.entry_periodo.get().strip()
        if not (periodo.isdigit() and len(periodo) == 5):
            self.log("⚠️ El periodo debe ser 5 dígitos. Ej: 20261")
            return
        if not self.archivo_txt:
            self.log("📂 Selecciona un archivo TXT primero.")
            return

        self.disable_controls(disabled=True)
        self.clear_console()
        self._cancelar = False
        threading.Thread(target=self.proceso_rastreo, args=(periodo,), daemon=True).start()

    def proceso_rastreo(self, periodo):
        self.log(f"⏳ Leyendo archivo: {os.path.basename(self.archivo_txt)}")

        try:
            with open(self.archivo_txt, "r", encoding="utf-8") as f:
                ids = [line.strip() for line in f if line.strip()]
        except Exception as e:
            self.log(f"❌ Error al leer el TXT: {e}")
            self.reset_buttons()
            return

        if not ids:
            self.log("❌ El archivo está vacío.")
            self.reset_buttons()
            return

        self.log(f"📋 {len(ids)} ID(s) cargados. Conectando a BD...")

        try:
            conn = psycopg2.connect(
                host=os.getenv('DB_HOST'),
                database=os.getenv('DB_NAME'),
                user=os.getenv('DB_USER'),
                password=os.getenv('DB_PASS'),
                port=os.getenv('DB_PORT')
            )
            cur = conn.cursor()

            query = """
                SELECT p.identification_number, ct.id_user,
                       ct.id_level_course, ct.ext_group_id, ct.is_active
                FROM profile p
                INNER JOIN course_token ct ON p.id_user = ct.id_user
                WHERE p.identification_number = %s AND ct.period = %s;
            """

            encontrados = []
            no_encontrados = []
            total = len(ids)

            self.log(f"🔍 Rastreando {total} ID(s) en periodo {periodo}...\n")

            for i, uid in enumerate(ids, 1):
                if self._cancelar:
                    self.log("🛑 Proceso cancelado.")
                    break

                self.update_progress(i, total)
                cur.execute(query, (uid, periodo))
                row = cur.fetchone()

                if row:
                    encontrados.append(row)
                    self.log(f"✅ {uid} → User: {row[1]} | Nivel: {row[2]} | Grupo: {row[3]}")
                else:
                    no_encontrados.append(uid)
                    self.log(f"❌ {uid} → NO ENCONTRADO")

            cur.close()
            conn.close()

            self.log("")
            self.log("=" * 60)
            self.log(f"📊 TOTAL: {len(encontrados)} encontrados | {len(no_encontrados)} no encontrados")
            self.log("=" * 60)

            self._exportar_reporte(periodo, ids, encontrados, no_encontrados)

        except Exception as e:
            self.log(f"❌ ERROR DE BD: {str(e)}")

        self.reset_buttons()

    def _exportar_reporte(self, periodo, ids, encontrados, no_encontrados):
        try:
            dir_base = os.path.join(
                os.path.expanduser("~"), "Documents", "Documentacion",
                "Reportes_Abblo"
            )
            os.makedirs(dir_base, exist_ok=True)

            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            nombre_base = f"rastreo_masivo_{timestamp}"
            ruta_txt = os.path.join(dir_base, f"{nombre_base}.txt")
            ruta_csv = os.path.join(dir_base, f"{nombre_base}.csv")

            ids_set_encontrados = {r[0] for r in encontrados}

            with open(ruta_txt, "w", encoding="utf-8") as f:
                f.write(f"RASTREO MASIVO BD - Periodo: {periodo}\n")
                f.write(f"Fecha: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Total IDs: {len(ids)}\n")
                f.write(f"Encontrados: {len(encontrados)}\n")
                f.write(f"No encontrados: {len(no_encontrados)}\n")
                f.write("=" * 70 + "\n\n")

                if encontrados:
                    f.write("--- ENCONTRADOS ---\n")
                    for r in encontrados:
                        f.write(f"✅ {r[0]} | User: {r[1]} | Nivel: {r[2]} | Grupo: {r[3]} | Active: {r[4]}\n")
                    f.write("\n")

                if no_encontrados:
                    f.write("--- NO ENCONTRADOS ---\n")
                    for uid in no_encontrados:
                        f.write(f"❌ {uid}\n")
                    f.write("\n")

                f.write("=" * 70 + "\n")
                f.write("FIN DEL REPORTE\n")

            self.log(f"📄 TXT: {ruta_txt}")

            import csv
            with open(ruta_csv, "w", newline="", encoding="utf-8-sig") as f:
                writer = csv.writer(f)
                writer.writerow(["Identificacion", "Estado", "ID User", "Nivel", "Grupo", "Activo"])
                for uid in ids:
                    if uid in ids_set_encontrados:
                        row = next(r for r in encontrados if r[0] == uid)
                        writer.writerow([uid, "ENCONTRADO", row[1], row[2], row[3], row[4]])
                    else:
                        writer.writerow([uid, "NO ENCONTRADO", "", "", "", ""])

            self.log(f"📄 CSV: {ruta_csv}")
            self.log("✅ Reporte exportado.")

        except Exception as e:
            self.log(f"❌ Error al exportar: {e}")


if __name__ == "__main__":
    app = RastreoMasivoDB()
    app.mainloop()
