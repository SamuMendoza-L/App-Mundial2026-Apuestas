"""
utils/styles.py
────────────────
Inyecta el CSS personalizado de la aplicación.
Separado en su propio archivo para facilitar el mantenimiento visual.
"""

import streamlit as st


def inject_css():
    st.markdown("""
    <style>
    /* ═══════════════════════════════════════════════════
       FUENTES Y BASE
    ═══════════════════════════════════════════════════ */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;900&family=JetBrains+Mono:wght@400;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    /* ═══════════════════════════════════════════════════
       CABECERA
    ═══════════════════════════════════════════════════ */
    .app-header {
        display: flex;
        align-items: center;
        gap: 18px;
        padding: 20px 0 10px;
    }
    .app-header .header-icon {
        font-size: 3rem;
        line-height: 1;
    }
    .app-header h1 {
        margin: 0;
        font-size: 2rem;
        font-weight: 900;
        letter-spacing: -0.03em;
        background: linear-gradient(135deg, #00c853, #00e5ff);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .app-header p {
        margin: 4px 0 0;
        font-size: 0.85rem;
        opacity: 0.65;
    }

    /* ═══════════════════════════════════════════════════
       ESTADO VACÍO / BIENVENIDA
    ═══════════════════════════════════════════════════ */
    .empty-state {
        text-align: center;
        padding: 60px 40px;
        border: 2px dashed rgba(255,255,255,0.15);
        border-radius: 16px;
        margin: 20px 0;
    }
    .empty-icon { font-size: 4rem; margin-bottom: 16px; }
    .empty-state h2 { font-size: 1.5rem; font-weight: 700; margin-bottom: 8px; }
    .empty-state p  { opacity: 0.65; max-width: 480px; margin: 0 auto 24px; line-height: 1.6; }

    .hint-grid {
        display: flex;
        justify-content: center;
        gap: 12px;
        flex-wrap: wrap;
    }
    .hint-card {
        padding: 10px 20px;
        border-radius: 8px;
        background: rgba(255,255,255,0.07);
        font-size: 0.85rem;
        font-weight: 500;
        border: 1px solid rgba(255,255,255,0.1);
    }

    /* ═══════════════════════════════════════════════════
       TARJETAS DE EQUIPO (selectores)
    ═══════════════════════════════════════════════════ */
    .team-card {
        padding: 16px;
        border-radius: 12px;
        margin-bottom: 8px;
        border: 1px solid rgba(255,255,255,0.08);
    }
    .home-card { background: linear-gradient(135deg, rgba(0,200,83,0.12), rgba(0,200,83,0.03)); }
    .away-card { background: linear-gradient(135deg, rgba(0,229,255,0.12), rgba(0,229,255,0.03)); }

    /* ═══════════════════════════════════════════════════
       TARJETAS DE PROBABILIDAD
    ═══════════════════════════════════════════════════ */
    .prob-card {
        padding: 24px 16px;
        border-radius: 14px;
        text-align: center;
        margin-bottom: 12px;
        border: 1px solid rgba(255,255,255,0.08);
    }
    .prob-label    { font-size: 0.9rem; font-weight: 600; margin-bottom: 8px; opacity: 0.8; }
    .prob-value    { font-size: 2.6rem; font-weight: 900; letter-spacing: -0.04em; font-family: 'JetBrains Mono', monospace; }
    .prob-sublabel { font-size: 0.75rem; opacity: 0.5; margin-top: 4px; }

    .home-win { background: linear-gradient(135deg, rgba(0,200,83,0.18), rgba(0,200,83,0.05)); }
    .home-win .prob-value { color: #00c853; }

    .draw { background: linear-gradient(135deg, rgba(255,193,7,0.18), rgba(255,193,7,0.05)); }
    .draw .prob-value { color: #ffc107; }

    .away-win { background: linear-gradient(135deg, rgba(0,229,255,0.18), rgba(0,229,255,0.05)); }
    .away-win .prob-value { color: #00e5ff; }

    /* ═══════════════════════════════════════════════════
       MÓDULO DE APUESTAS
    ═══════════════════════════════════════════════════ */
    .bet-optimal {
        background: linear-gradient(135deg, rgba(0,200,83,0.2), rgba(0,200,83,0.07));
        border: 1px solid rgba(0,200,83,0.4);
        border-radius: 10px;
        padding: 14px 16px;
        font-size: 0.85rem;
        line-height: 1.6;
        color: #b9f6ca;
    }
    .bet-no-value {
        background: linear-gradient(135deg, rgba(255,152,0,0.18), rgba(255,152,0,0.05));
        border: 1px solid rgba(255,152,0,0.35);
        border-radius: 10px;
        padding: 14px 16px;
        font-size: 0.85rem;
        line-height: 1.6;
        color: #ffe0b2;
    }

    /* ═══════════════════════════════════════════════════
       DISCLAIMER
    ═══════════════════════════════════════════════════ */
    .disclaimer {
        margin-top: 20px;
        padding: 12px 16px;
        border-radius: 8px;
        background: rgba(255,255,255,0.04);
        border-left: 3px solid rgba(255,255,255,0.2);
        font-size: 0.78rem;
        opacity: 0.6;
        line-height: 1.5;
    }

    /* ═══════════════════════════════════════════════════
       AJUSTES GENERALES DE STREAMLIT
    ═══════════════════════════════════════════════════ */
    .stProgress > div > div > div > div {
        border-radius: 99px;
    }
    div[data-testid="stMetricValue"] {
        font-family: 'JetBrains Mono', monospace;
        font-weight: 600;
    }
    section[data-testid="stSidebar"] {
        border-right: 1px solid rgba(255,255,255,0.07);
    }
    </style>
    """, unsafe_allow_html=True)
