import customtkinter as ctk
import psycopg2
import os
from dotenv import load_dotenv
from utilidades import centrar_ventana, construir_consola

load_dotenv()

class BuscadorDB(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Consulta de Base de Datos - Producción")
        self.configure(fg_color="#0F172A")
        centrar_ventana(self, 750, 550)

        self.label_titulo = ctk.CTkLabel(
            self, text="BUSCAR ESTUDIANTE", 
            font=ctk.CTkFont(family="Bahnschrift", size=18, weight="bold"),
            text_color="#F8FAFC"
        )
        self.label_titulo.pack(pady=20)
        self.frame_inputs = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_inputs.pack(fill="x", padx=40)

        self.entry_id = ctk.CTkEntry(
            self.frame_inputs, placeholder_text="Identificacion Estudiante",
            height=40, font=("Consolas", 14)
        )
        self.entry_id.pack(fill="x", pady=5)

        self.periodo_por_defecto = "20261" # Cambia esto cuando pases al siguiente semestre

        # ... (resto de tu código de frame_inputs)

        self.entry_periodo = ctk.CTkEntry(
            self.frame_inputs, 
            height=40, 
            font=("Consolas", 14)
        )
        # Insertamos el texto directamente
        self.entry_periodo.insert(0, self.periodo_por_defecto)
        self.entry_periodo.pack(fill="x", pady=5)

        self.btn_buscar = ctk.CTkButton(
            self, text="🔍 EJECUTAR CONSULTA", 
            fg_color="#3B82F6", hover_color="#2563EB",
            height=45, font=("Bahnschrift", 14, "bold"),
            command=self.ejecutar_consulta
        )
        self.btn_buscar.pack(pady=20)

        construir_consola(self, color_texto="#60A5FA", alto=200)

    def ejecutar_consulta(self):
        identificacion = self.entry_id.get().strip()
        periodo = self.entry_periodo.get().strip()

        if not identificacion or not periodo:
            self.log("Error: Debes completar ambos campos.") # type: ignore
            return

        self.log(f"Consultando datos para ID: {identificacion}...") # type: ignore
        
        try:
            conn = psycopg2.connect(
                host=os.getenv('DB_HOST'),
                database=os.getenv('DB_NAME'),
                user=os.getenv('DB_USER'),
                password=os.getenv('DB_PASS'),
                port=os.getenv('DB_PORT')
            )
            cur = conn.cursor()

            # Tu consulta con los 6 campos
            query = """
                SELECT 
                    p.identification_number, 
                    ct.id_user,
                    ct.id_level_course,
                    ct.ext_group_id, 
                    ct.is_active
                FROM profile p
                INNER JOIN course_token ct ON p.id_user = ct.id_user
                WHERE p.identification_number = %s
                AND ct.period = %s;
            """
            
            cur.execute(query, (identificacion, periodo))
            resultados = cur.fetchall()

            if resultados:
                self.log("-" * 60) # type: ignore
                for r in resultados:
                    # Desempaquetamos los 6 datos en orden
                    ident = r[0]      # p.identification_number
                    user_id = r[1]    # ct.id_user
                    nivel = r[2]      # ct.id_level_course (Nivel de inglés)
                    grupo = r[3]      # ct.ext_group_id
                    activo = r[4]     # ct.is_active (Esto devolverá True o False directamente)

                    # Formateamos la salida para que veas todo
                    msg = (f"ID: {ident} | User: {user_id} | Nivel: {nivel} | "
                           f"Grupo: {grupo} | Active: {activo}")
                    self.log(msg) # type: ignore
                self.log("-" * 60) # type: ignore
            else:
                self.log(f"No se encontraron datos para {identificacion} en el periodo {periodo}.") # type: ignore

            cur.close()
            conn.close()

        except Exception as e:
            self.log(f"ERROR DE BD: {str(e)}") # type: ignore

if __name__ == "__main__":
    app = BuscadorDB()
    app.mainloop()