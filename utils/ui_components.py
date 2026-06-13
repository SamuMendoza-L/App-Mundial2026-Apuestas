"""
utils/ui_components.py
───────────────────────
Componentes de interfaz reutilizables para la app.
Separa la lógica de presentación del resto del código.
"""

import streamlit as st


# ══════════════════════════════════════════════════════════════════════
#  CABECERA
# ══════════════════════════════════════════════════════════════════════
def render_header():
    st.markdown("""
    <div class="app-header">
        <span class="header-icon">⚽</span>
        <div>
            <h1>Football Predictor</h1>
            <p>Análisis estadístico local · Predicciones H2H · Valor de apuesta</p>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.divider()


# ══════════════════════════════════════════════════════════════════════
#  SELECTOR DE EQUIPOS
# ══════════════════════════════════════════════════════════════════════
def render_match_selector(teams: list[str]) -> tuple[str, str, bool]:
    """
    Renderiza los dos selectboxes y el botón de cálculo.
    Devuelve (team_a, team_b, button_clicked).
    """
    st.markdown("### 🆚 Configura el partido")

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="team-card home-card">', unsafe_allow_html=True)
        st.markdown("**🏠 Equipo Local**")
        team_a = st.selectbox(
            "Selecciona el Equipo A (Local)",
            options=[""] + teams,
            key="sel_team_a",
            label_visibility="collapsed",
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="team-card away-card">', unsafe_allow_html=True)
        st.markdown("**✈️ Equipo Visitante**")
        team_b = st.selectbox(
            "Selecciona el Equipo B (Visitante)",
            options=[""] + teams,
            key="sel_team_b",
            label_visibility="collapsed",
        )
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    clicked = st.button(
        "⚡ Calcular Probabilidades",
        type="primary",
        use_container_width=True,
        disabled=(not team_a or not team_b),
    )
    return team_a or "", team_b or "", clicked


# ══════════════════════════════════════════════════════════════════════
#  RESULTADOS DE PREDICCIÓN
# ══════════════════════════════════════════════════════════════════════
def render_prediction_results(team_a: str, team_b: str, probs: dict, h2h_info: dict):
    """
    Muestra las tres probabilidades (H, D, A) y el historial H2H.
    """
    p_home  = round(probs["H"] * 100, 1)
    p_draw  = round(probs["D"] * 100, 1)
    p_away  = round(probs["A"] * 100, 1)

    st.markdown("---")
    st.markdown("### 📊 Probabilidades del Partido")

    # ── Métricas principales ─────────────────────────────────────────
    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(f"""
        <div class="prob-card home-win">
            <div class="prob-label">🏠 {team_a}</div>
            <div class="prob-value">{p_home}%</div>
            <div class="prob-sublabel">Victoria Local</div>
        </div>""", unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="prob-card draw">
            <div class="prob-label">🤝 Empate</div>
            <div class="prob-value">{p_draw}%</div>
            <div class="prob-sublabel">Resultado igualado</div>
        </div>""", unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class="prob-card away-win">
            <div class="prob-label">✈️ {team_b}</div>
            <div class="prob-value">{p_away}%</div>
            <div class="prob-sublabel">Victoria Visitante</div>
        </div>""", unsafe_allow_html=True)

    # ── Barras de probabilidad ───────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown(f"**{team_a}** &nbsp;&nbsp; ({p_home}%)")
    st.progress(probs["H"], text="")

    st.markdown(f"**Empate** &nbsp;&nbsp; ({p_draw}%)")
    st.progress(probs["D"], text="")

    st.markdown(f"**{team_b}** &nbsp;&nbsp; ({p_away}%)")
    st.progress(probs["A"], text="")

    # ── Estadísticas de cada equipo ──────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    with st.expander("📋 Estadísticas individuales de cada equipo"):
        hs = h2h_info.get("home_stats", {})
        as_ = h2h_info.get("away_stats", {})

        col_h, col_a = st.columns(2)
        with col_h:
            st.markdown(f"**{team_a}**")
            st.metric("Partidos jugados",  hs.get("n_matches", "—"))
            st.metric("% victorias",       f"{round(hs.get('win_rate', 0)*100,1)}%")
            st.metric("Goles/partido",     round(hs.get('avg_goals_scored', 0), 2))
            st.metric("Recibidos/partido", round(hs.get('avg_goals_conceded', 0), 2))
            st.metric("Forma reciente",    round(hs.get('form_points', 0), 2))

        with col_a:
            st.markdown(f"**{team_b}**")
            st.metric("Partidos jugados",  as_.get("n_matches", "—"))
            st.metric("% victorias",       f"{round(as_.get('win_rate', 0)*100,1)}%")
            st.metric("Goles/partido",     round(as_.get('avg_goals_scored', 0), 2))
            st.metric("Recibidos/partido", round(as_.get('avg_goals_conceded', 0), 2))
            st.metric("Forma reciente",    round(as_.get('form_points', 0), 2))

    # ── Historial directo ─────────────────────────────────────────────
    n_h2h = h2h_info.get("n_matches", 0)
    with st.expander(f"🔁 Historial directo H2H ({n_h2h} enfrentamientos)"):
        if n_h2h == 0:
            st.info("No hay historial directo entre estos dos equipos en los datasets cargados.")
        else:
            st.markdown(f"""
            | Métrica | Valor |
            |---|---|
            | Victorias {team_a}   | {h2h_info['home_win_rate']}% |
            | Empates               | {h2h_info['draw_rate']}% |
            | Victorias {team_b}   | {h2h_info['away_win_rate']}% |
            """)

            recent = h2h_info.get("recent_h2h", [])
            if recent:
                st.markdown("**Últimos 5 enfrentamientos:**")
                import pandas as pd
                st.dataframe(
                    pd.DataFrame(recent).rename(columns={
                        "team_home": "Local", "team_away": "Visitante",
                        "goals_home": "Gol.L", "goals_away": "Gol.V",
                        "result": "Res."
                    }),
                    use_container_width=True,
                    hide_index=True,
                )


# ══════════════════════════════════════════════════════════════════════
#  MÓDULO DE APUESTAS
# ══════════════════════════════════════════════════════════════════════
def render_betting_module(team_a: str, team_b: str, probs: dict):
    """
    Calcula el Valor Esperado y muestra si la apuesta tiene valor matemático.
    Fórmula: Value = (prob_modelo / 100) * cuota
      Si Value > 1.0  → apuesta con valor positivo (favorable)
      Si Value ≤ 1.0  → sin valor matemático
    """
    st.markdown("---")
    st.markdown("### 💰 Módulo de Valor de Apuesta")
    st.caption("Ingresa las cuotas que ofrecen las casas de apuestas para este partido.")

    col1, col2, col3 = st.columns(3)
    with col1:
        odds_home = st.number_input(
            f"Cuota — {team_a} (Local)",
            min_value=1.01, max_value=50.0, value=2.0, step=0.05,
            key="odds_home",
        )
    with col2:
        odds_draw = st.number_input(
            "Cuota — Empate",
            min_value=1.01, max_value=50.0, value=3.2, step=0.05,
            key="odds_draw",
        )
    with col3:
        odds_away = st.number_input(
            f"Cuota — {team_b} (Visitante)",
            min_value=1.01, max_value=50.0, value=3.5, step=0.05,
            key="odds_away",
        )

    st.markdown("<br>", unsafe_allow_html=True)
    if st.button("🔍 Analizar Valor de Apuesta", use_container_width=True):
        _evaluate_bet(team_a, team_b, probs, odds_home, odds_draw, odds_away)


def _evaluate_bet(team_a, team_b, probs, odds_home, odds_draw, odds_away):
    """Calcula y renderiza el análisis de valor para las tres opciones."""
    bets = [
        ("home", f"🏠 {team_a}",      probs["H"], odds_home),
        ("draw", "🤝 Empate",          probs["D"], odds_draw),
        ("away", f"✈️ {team_b}",      probs["A"], odds_away),
    ]

    st.markdown("#### Resultados del Análisis de Valor")

    for bet_id, label, prob, odds in bets:
        value        = prob * odds          # Fórmula: p_modelo * cuota
        implied_prob = round((1 / odds) * 100, 1)
        model_prob   = round(prob * 100, 1)
        diff         = round(model_prob - implied_prob, 1)
        margin       = round((value - 1) * 100, 1)

        with st.container():
            col_info, col_verdict = st.columns([3, 2])

            with col_info:
                st.markdown(f"**{label}**")
                st.markdown(f"""
                | | |
                |---|---|
                | Probabilidad del modelo | **{model_prob}%** |
                | Probabilidad implícita (casa) | {implied_prob}% |
                | Diferencia | {'▲' if diff > 0 else '▼'} {abs(diff)} pp |
                | Valor calculado | `{round(value, 4)}` |
                | Margen de valor | {margin:+.1f}% |
                """)

            with col_verdict:
                st.markdown("<br><br>", unsafe_allow_html=True)
                if value > 1.0:
                    st.markdown(f"""
                    <div class="bet-optimal">
                        ✅ <strong>¡Apuesta Óptima!</strong><br>
                        La cuota <strong>{odds:.2f}</strong> ofrece valor matemático para <strong>{label}</strong>.<br>
                        El modelo estima una probabilidad real superior a la de la casa de apuestas.
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="bet-no-value">
                        ⚠️ <strong>Sin valor matemático</strong><br>
                        La cuota <strong>{odds:.2f}</strong> no justifica el riesgo estadístico
                        según el modelo. La casa de apuestas tiene ventaja en esta selección.
                    </div>
                    """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

    # ── Nota de responsabilidad ──────────────────────────────────────
    st.markdown("""
    <div class="disclaimer">
        ⚠️ <strong>Nota:</strong> Este análisis es estrictamente estadístico y educativo.
        El valor matemático no garantiza ganancias. Las apuestas deportivas conllevan riesgo
        de pérdida económica. Apuesta con responsabilidad.
    </div>
    """, unsafe_allow_html=True)
