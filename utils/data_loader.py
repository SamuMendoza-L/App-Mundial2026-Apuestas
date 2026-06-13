"""
utils/data_loader.py
────────────────────
Componente de carga de archivos.
Lee CSV y XLSX desde el uploader de Streamlit y devuelve DataFrames crudos.

╔══════════════════════════════════════════════════════════════╗
║  DATASETS LOCALES — CÓMO APUNTAR A TUS ARCHIVOS PROPIOS     ║
╠══════════════════════════════════════════════════════════════╣
║  Si quieres que la app cargue AUTOMÁTICAMENTE tus datasets  ║
║  (sin usar el uploader), edita la sección marcada abajo     ║
║  con el texto  «>>> PEGA AQUÍ TUS RUTAS <<<»               ║
║                                                              ║
║  Ejemplo:                                                    ║
║    DEFAULT_PATHS = {                                         ║
║      "historial" : "data/historial_partidos.csv",           ║
║      "estadisticas": "data/stats_equipos.xlsx",             ║
║      "calendario"  : "data/calendario_grupos.csv",          ║
║    }                                                         ║
║                                                              ║
║  Deja la lista vacía  DEFAULT_PATHS = {}  para usar solo    ║
║  el uploader interactivo del sidebar.                       ║
╚══════════════════════════════════════════════════════════════╝
"""

import io
import pandas as pd
import streamlit as st

# ══════════════════════════════════════════════════════════════════════
#  >>> PEGA AQUÍ TUS RUTAS DE ARCHIVOS LOCALES <<<
#  Formato:  { "nombre_descriptivo": "ruta/relativa/o/absoluta.csv" }
#  Puedes agregar tantas entradas como datasets tengas.
#  Si prefieres usar solo el uploader, deja DEFAULT_PATHS = {}
# ══════════════════════════════════════════════════════════════════════
DEFAULT_PATHS: dict[str, str] = {
    # "historial"    : "data/historial_partidos.csv",     # ← EJEMPLO
    # "estadisticas" : "data/stats_equipos.xlsx",         # ← EJEMPLO
    # "calendario"   : "data/calendario_grupos.csv",      # ← EJEMPLO
}
# ══════════════════════════════════════════════════════════════════════


def _read_file(file_obj, filename: str) -> pd.DataFrame | None:
    """
    Lee un archivo (objeto BytesIO o ruta string) como DataFrame.
    Soporta .csv y .xlsx / .xls.
    """
    try:
        if isinstance(file_obj, str):
            # Ruta de archivo local
            ext = file_obj.rsplit(".", 1)[-1].lower()
            if ext == "csv":
                return pd.read_csv(file_obj, encoding="utf-8-sig", low_memory=False)
            elif ext in ("xlsx", "xls"):
                return pd.read_excel(file_obj)
            else:
                st.warning(f"Formato no soportado: {file_obj}")
                return None
        else:
            # Objeto subido por el uploader de Streamlit
            ext = filename.rsplit(".", 1)[-1].lower()
            content = file_obj.read()
            if ext == "csv":
                return pd.read_csv(io.BytesIO(content), encoding="utf-8-sig", low_memory=False)
            elif ext in ("xlsx", "xls"):
                return pd.read_excel(io.BytesIO(content))
            else:
                st.warning(f"Formato no soportado: {filename}")
                return None
    except Exception as e:
        st.error(f"Error leyendo «{filename}»: {e}")
        return None


def render_data_loader() -> dict[str, pd.DataFrame]:
    """
    Renderiza el uploader en el sidebar y también carga rutas predefinidas.
    Devuelve un diccionario  { nombre: DataFrame }  con todos los datasets.
    """
    raw_data: dict[str, pd.DataFrame] = {}

    # ── 1. Cargar rutas predefinidas (DEFAULT_PATHS) ──────────────────
    if DEFAULT_PATHS:
        st.markdown("**Datasets automáticos** (rutas configuradas en el código):")
        for name, path in DEFAULT_PATHS.items():
            df = _read_file(path, path)
            if df is not None:
                raw_data[name] = df
                st.markdown(f"  ✅ `{path}` → {len(df)} filas")
            else:
                st.markdown(f"  ❌ `{path}` — no se pudo cargar")

        st.divider()

    # ── 2. Uploader interactivo ───────────────────────────────────────
    uploaded_files = st.file_uploader(
        "Sube archivos adicionales (.CSV o .XLSX)",
        type=["csv", "xlsx", "xls"],
        accept_multiple_files=True,
        help="Puedes subir el historial, estadísticas y calendario juntos.",
    )

    for uf in (uploaded_files or []):
        df = _read_file(uf, uf.name)
        if df is not None:
            key = uf.name.rsplit(".", 1)[0]          # nombre sin extensión
            # Evitar colisiones de nombre
            if key in raw_data:
                key = f"{key}_{len(raw_data)}"
            raw_data[key] = df

    # ── 3. Vista previa ───────────────────────────────────────────────
    if raw_data:
        st.markdown(f"**{len(raw_data)} dataset(s) cargados:**")
        for name, df in raw_data.items():
            with st.expander(f"👁 {name}  ({df.shape[0]} × {df.shape[1]})"):
                st.dataframe(df.head(5), use_container_width=True)

    return raw_data
