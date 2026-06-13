"""
╔══════════════════════════════════════════════════════════════════════════════╗
║          FOOTBALL PREDICTOR — Análisis Local y Apuestas de Valor            ║
║          Arquitectura Multi-Archivo | Python + Streamlit + Scikit-Learn     ║
╚══════════════════════════════════════════════════════════════════════════════╝

PUNTO DE ENTRADA PRINCIPAL.
Ejecutar con:  streamlit run app.py
"""

import streamlit as st

# ── Configuración de la página ──────────────────────────────────────────────
st.set_page_config(
    page_title="Football Predictor",
    page_icon="⚽",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Módulos internos ─────────────────────────────────────────────────────────
from utils.data_loader   import render_data_loader
from utils.preprocessor  import build_master_dataset
from utils.model_trainer import train_model
from utils.ui_components import (
    render_header,
    render_match_selector,
    render_prediction_results,
    render_betting_module,
)

# ── Estilos globales ─────────────────────────────────────────────────────────
from utils.styles import inject_css
inject_css()

# ════════════════════════════════════════════════════════════════════════════
#  ESTADO DE SESIÓN — valores persistentes entre re-renders de Streamlit
# ════════════════════════════════════════════════════════════════════════════
defaults = {
    "df_master"  : None,   # DataFrame unificado tras preprocesar
    "model"      : None,   # Modelo entrenado (clasificador)
    "scaler"     : None,   # Escalador de features
    "label_enc"  : None,   # LabelEncoder para nombres de equipos
    "feature_cols": None,  # Lista de columnas de features usadas
    "teams"      : [],     # Lista de equipos disponibles
    "trained"    : False,  # Flag: ¿ya se entrenó el modelo?
}
for key, val in defaults.items():
    if key not in st.session_state:
        st.session_state[key] = val

# ════════════════════════════════════════════════════════════════════════════
#  CABECERA PRINCIPAL
# ════════════════════════════════════════════════════════════════════════════
render_header()

# ════════════════════════════════════════════════════════════════════════════
#  SIDEBAR — Carga de archivos
# ════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("## 📂 Carga de Datasets")
    st.caption("Sube mínimo 1 archivo. El sistema unificará la información automáticamente.")

    raw_data = render_data_loader()   # devuelve dict con dataframes crudos

    if raw_data:
        with st.spinner("🔄 Unificando y limpiando datos…"):
            df_master = build_master_dataset(raw_data)

        if df_master is not None and not df_master.empty:
            st.session_state["df_master"] = df_master
            teams = sorted(df_master["team_home"].dropna().unique().tolist() +
                           df_master["team_away"].dropna().unique().tolist())
            st.session_state["teams"] = sorted(set(teams))
            st.success(f"✅ {len(df_master)} partidos unificados · {len(st.session_state['teams'])} equipos")

            # ── Entrenar modelo ──────────────────────────────────────────
            with st.spinner("🧠 Entrenando modelo predictivo…"):
                model, scaler, label_enc, feature_cols, report = train_model(df_master)

            if model is not None:
                st.session_state["model"]       = model
                st.session_state["scaler"]      = scaler
                st.session_state["label_enc"]   = label_enc
                st.session_state["feature_cols"]= feature_cols
                st.session_state["trained"]     = True
                with st.expander("📊 Reporte de entrenamiento"):
                    st.text(report)
            else:
                st.error("No se pudo entrenar el modelo. Revisa que los datasets tengan datos suficientes.")
        else:
            st.warning("⚠️ Los archivos cargados no generaron datos utilizables. Verifica las columnas.")

# ════════════════════════════════════════════════════════════════════════════
#  CUERPO PRINCIPAL — Predicciones y apuestas
# ════════════════════════════════════════════════════════════════════════════
if not st.session_state["trained"]:
    # ── Estado vacío / bienvenida ────────────────────────────────────────
    st.markdown("""
    <div class="empty-state">
        <div class="empty-icon">⚽</div>
        <h2>Sube tus datasets para comenzar</h2>
        <p>Usa el panel lateral para cargar tus archivos <strong>.CSV</strong> o <strong>.XLSX</strong>.<br>
        El sistema espera columnas como <code>team_home</code>, <code>team_away</code>,
        <code>goals_home</code>, <code>goals_away</code> y <code>date</code>.</p>
        <div class="hint-grid">
            <div class="hint-card">📋 Historial de partidos</div>
            <div class="hint-card">📈 Estadísticas por equipo</div>
            <div class="hint-card">📅 Calendario / Grupos</div>
        </div>
    </div>
    """, unsafe_allow_html=True)
else:
    # ── Selectores de equipo ─────────────────────────────────────────────
    team_a, team_b, calc_clicked = render_match_selector(st.session_state["teams"])

    if calc_clicked and team_a and team_b:
        if team_a == team_b:
            st.error("❌ Los dos equipos no pueden ser el mismo.")
        else:
            # ── Predicción ────────────────────────────────────────────
            from utils.predictor import predict_match
            probs, h2h_info = predict_match(
                team_a, team_b,
                st.session_state["df_master"],
                st.session_state["model"],
                st.session_state["scaler"],
                st.session_state["label_enc"],
                st.session_state["feature_cols"],
            )

            if probs is not None:
                render_prediction_results(team_a, team_b, probs, h2h_info)
                render_betting_module(team_a, team_b, probs)
            else:
                st.error("No se pudo calcular la predicción. Puede que uno de los equipos no tenga historial suficiente.")
