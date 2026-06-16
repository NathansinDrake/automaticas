import os
import threading
import customtkinter as ctk
from utilidades import seleccionar_una_carpeta, leer_csv_seguro
from base_window import BaseWindow


class BuscadorEstudiantes(BaseWindow):
    APP_TITLE = "Buscador Visual de Estudiantes"
    WIDTH = 820
    HEIGHT = 550
    COLOR_BARRA = "#B90F83"
    COLOR_CONSOLE = "#D946EF"

    def build_ui(self):
        self.build_header("👤 BUSCADOR DE ESTUDIANTES", "#B90F83")

        self.entry_termino = ctk.CTkEntry(
            self, placeholder_text="Ingresa Nombre o ID",
            width=400, height=40, font=ctk.CTkFont(size=14)
        )
        self.entry_termino.pack(pady=10)
        self.bind_enter(self.entry_termino, self.iniciar_busqueda)

        self.build_progress(self.COLOR_BARRA)
        self.build_console()

        self.build_action_buttons(
            texto_ejecutar="🔍 BUSCAR",
            color_ejecutar="#B90F83",
            hover_ejecutar="#8E0061",
            cmd_ejecutar=self.iniciar_busqueda,
            cmd_cancelar=self.on_escape,
        )

        self.log("Listo para buscar. Selecciona una carpeta.")

    def on_escape(self):
        if hasattr(self, 'btn_cancelar') and self.btn_cancelar.cget('state') == 'normal':
            self._cancelar = True
            self.log("🛑 Cancelando operación...")

    def iniciar_busqueda(self):
        termino = self.entry_termino.get().strip().lower()
        if not termino:
            self.log("⚠️ Escribe algo para buscar.")
            return

        self.disable_controls(disabled=True)
        self._cancelar = False
        threading.Thread(target=self.proceso_busqueda, args=(termino,), daemon=True).start()

    def proceso_busqueda(self, termino):
        archivos_csv = seleccionar_una_carpeta()

        if not archivos_csv:
            self.log("❌ No se seleccionó carpeta o no hay archivo CSV.")
            self.reset_buttons()
            return

        total = len(archivos_csv)
        self.log(f"Iniciando búsqueda de '{termino}' en {total} archivos...")

        for i, ruta in enumerate(archivos_csv, 1):
            if self._cancelar:
                break

            self.update_progress(i, total)
            df = leer_csv_seguro(ruta)

            if df is not None:
                mask = df.apply(
                    lambda row: row.astype(str).str.contains(termino, case=False).any(),
                    axis=1
                )
                resultados = df[mask]

                if not resultados.empty:
                    nombre_archivo = os.path.basename(ruta)
                    self.log(f"✅ ENCONTRADO en: {nombre_archivo}")
                    self.log(f"📍 Ruta: {os.path.abspath(ruta)}")
                    self.log(f"DATOS:\n{resultados.to_string(index=False)}\n" + "-"*30)

        self.log("🏁 Búsqueda finalizada.")
        self.reset_buttons()


if __name__ == "__main__":
    app = BuscadorEstudiantes()
    app.mainloop()
