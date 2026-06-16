import os
import threading
import pandas as pd
import customtkinter as ctk
from utilidades import (
    seleccionar_una_carpeta, leer_csv_seguro,
    extraer_nivel_columna, PATHS
)
from base_window import BaseWindow


class BuscadorMasivoGUI(BaseWindow):
    APP_TITLE = "Buscador Masivo"
    WIDTH = 700
    HEIGHT = 580
    COLOR_BARRA = "#07537E"
    COLOR_CONSOLE = "#22D3EE"

    def build_ui(self):
        self.build_header("🔍 BUSCADOR MASIVO", "#07537E")

        ctk.CTkLabel(
            self, text="IDs o nombres a buscar (separados por coma):",
            font=ctk.CTkFont(family="Bahnschrift", size=13),
            text_color="#94A3B8"
        ).pack(anchor="w", padx=40)

        self.entry_terminos = ctk.CTkEntry(
            self, placeholder_text="Ej: 12345, 67890, Juan Pérez",
            width=500, height=40, font=ctk.CTkFont(size=14)
        )
        self.entry_terminos.pack(pady=10)
        self.bind_enter(self.entry_terminos, self.iniciar_busqueda)

        self.build_progress(self.COLOR_BARRA)
        self.build_console(self.COLOR_CONSOLE, 200)

        self.build_action_buttons(
            texto_ejecutar="🔍 BUSCAR Y GENERAR REPORTE",
            color_ejecutar="#07537E",
            hover_ejecutar="#1481BB",
            cmd_ejecutar=self.iniciar_busqueda,
            cmd_cancelar=self.on_escape,
        )

    def on_escape(self):
        if hasattr(self, 'btn_cancelar') and self.btn_cancelar.cget('state') == 'normal':
            self._cancelar = True
            self.log("🛑 Cancelando operación...")

    def iniciar_busqueda(self):
        entrada = self.entry_terminos.get().strip()
        if not entrada:
            self.log("⚠️ Ingresa al menos un término para buscar.")
            return

        self.disable_controls(disabled=True)
        self._cancelar = False
        threading.Thread(target=self.proceso_busqueda, args=(entrada,), daemon=True).start()

    def proceso_busqueda(self, entrada):
        self.log("📂 Selecciona la carpeta con los archivos CSV...")
        archivos_csv = seleccionar_una_carpeta()

        if not archivos_csv:
            self.log("❌ No hay archivos para buscar.")
            self.reset_buttons()
            return

        terminos = [t.strip().lower() for t in entrada.split(",") if t.strip()]
        if not terminos:
            self.log("❌ No ingresaste términos válidos.")
            self.reset_buttons()
            return

        if not os.path.exists(PATHS["REPORTES_DIR"]):
            os.makedirs(PATHS["REPORTES_DIR"])

        niveles_por_termino = {t: [] for t in terminos}
        total_archivos = len(archivos_csv)
        self.log(f"Buscando {len(terminos)} término(s) en {total_archivos} archivos...")

        for i, ruta in enumerate(archivos_csv, 1):
            if self._cancelar:
                self.log("🛑 Búsqueda cancelada.")
                break

            self.update_progress(i, total_archivos)
            df = leer_csv_seguro(ruta)

            if df is not None:
                col_nivel_idx = extraer_nivel_columna(df)
                df_str = df.astype(str).apply(lambda x: x.str.lower())

                for t in terminos:
                    mask = df_str.apply(
                        lambda row: row.str.contains(t, na=False).any(), axis=1
                    )
                    coincidencias = df[mask]

                    if not coincidencias.empty:
                        for _, fila in coincidencias.iterrows():
                            valor_nivel = "N/A"
                            if col_nivel_idx is not None:
                                valor_nivel = str(fila.iloc[col_nivel_idx]).strip()

                            if valor_nivel not in niveles_por_termino[t]:
                                niveles_por_termino[t].append(valor_nivel)

                        self.log(f"✅: {t} en {os.path.basename(ruta)}")

        resumen_final = []
        for t in terminos:
            encontrado = len(niveles_por_termino[t]) > 0
            resumen_final.append({
                'IDENTIFICACION': t,
                'ESTADO': "Aparece en plantilla de cargue" if encontrado else "No aparece en plantilla de cargue",
                'NIVEL INGLES': ", ".join(niveles_por_termino[t]) if encontrado else ""
            })

        self.log("-" * 65)
        for r in resumen_final:
            self.log(f"{r['IDENTIFICACION']:<25} | {r['ESTADO']:<40} | {r['NIVEL INGLES']}")
        self.log("-" * 65)
        self.log("🏁 Búsqueda finalizada.")
        self.reset_buttons()


if __name__ == "__main__":
    app = BuscadorMasivoGUI()
    app.mainloop()
