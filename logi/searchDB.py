import os
import customtkinter as ctk
import psycopg2
from dotenv import load_dotenv
from base_window import BaseWindow

load_dotenv()


class BuscadorDB(BaseWindow):
    APP_TITLE = "Consulta de Base de Datos - Producción"
    WIDTH = 750
    HEIGHT = 550
    COLOR_CONSOLE = "#60A5FA"

    def build_ui(self):
        self.build_header("🔍 BUSCAR ESTUDIANTE")

        self.frame_inputs = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_inputs.pack(fill="x", padx=40)

        self.entry_id = ctk.CTkEntry(
            self.frame_inputs, placeholder_text="Identificación Estudiante",
            height=40, font=ctk.CTkFont(family="Consolas", size=14)
        )
        self.entry_id.pack(fill="x", pady=5)
        self.bind_enter(self.entry_id, self.ejecutar_consulta)

        self.entry_periodo = ctk.CTkEntry(
            self.frame_inputs, height=40,
            font=ctk.CTkFont(family="Consolas", size=14)
        )
        self.entry_periodo.insert(0, "20261")
        self.entry_periodo.pack(fill="x", pady=5)
        self.bind_enter(self.entry_periodo, self.ejecutar_consulta)

        self.btn_buscar = ctk.CTkButton(
            self, text="🔍 EJECUTAR CONSULTA",
            fg_color="#3B82F6", hover_color="#2563EB",
            height=45, font=ctk.CTkFont(family="Bahnschrift", size=14, weight="bold"),
            command=self.ejecutar_consulta
        )
        self.btn_buscar.pack(pady=20)

        self.build_console("#60A5FA", 200)
        self.focus_first(self.entry_id)

    def ejecutar_consulta(self):
        identificacion = self.entry_id.get().strip()
        periodo = self.entry_periodo.get().strip()

        if not identificacion or not periodo:
            self.log("⚠️ Debes completar ambos campos.")
            return

        self.log(f"Consultando datos para ID: {identificacion}...")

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

            cur.execute(query, (identificacion, periodo))
            resultados = cur.fetchall()

            if resultados:
                self.log("-" * 60)
                for r in resultados:
                    self.log(f"ID: {r[0]} | User: {r[1]} | Nivel: {r[2]} | "
                             f"Grupo: {r[3]} | Active: {r[4]}")
                self.log("-" * 60)
                self.log(f"✅ {len(resultados)} registro(s) encontrado(s).")
            else:
                self.log(f"❌ No se encontraron datos para {identificacion} en el periodo {periodo}.")

            cur.close()
            conn.close()

        except Exception as e:
            self.log(f"❌ ERROR DE BD: {str(e)}")


if __name__ == "__main__":
    app = BuscadorDB()
    app.mainloop()
