"""
utils/predictor.py
───────────────────
Genera la predicción para un partido específico usando el modelo entrenado.
Calcula features en tiempo real para el enfrentamiento solicitado.
"""

import pandas as pd
import numpy as np

from utils.model_trainer import _team_stats, _h2h_stats


def predict_match(
    team_home   : str,
    team_away   : str,
    df          : pd.DataFrame,
    model,
    scaler,
    label_enc,
    feature_cols: list[str],
) -> tuple[dict | None, dict]:
    """
    Calcula las probabilidades para un partido específico.

    Retorna:
        probs    : {"H": float, "D": float, "A": float}  (suman 1.0)
        h2h_info : diccionario con datos del historial directo
    """
    try:
        # ── Estadísticas de cada equipo ──────────────────────────────
        sh  = _team_stats(df, team_home)
        sa  = _team_stats(df, team_away)
        h2h = _h2h_stats(df, team_home, team_away)

        # ── Construir vector de features ─────────────────────────────
        record = {
            "home_win_rate"          : sh["win_rate"],
            "home_draw_rate"         : sh["draw_rate"],
            "home_loss_rate"         : sh["loss_rate"],
            "home_avg_scored"        : sh["avg_goals_scored"],
            "home_avg_conceded"      : sh["avg_goals_conceded"],
            "home_form"              : sh["form_points"],
            "away_win_rate"          : sa["win_rate"],
            "away_draw_rate"         : sa["draw_rate"],
            "away_loss_rate"         : sa["loss_rate"],
            "away_avg_scored"        : sa["avg_goals_scored"],
            "away_avg_conceded"      : sa["avg_goals_conceded"],
            "away_form"              : sa["form_points"],
            "diff_win_rate"          : sh["win_rate"]          - sa["win_rate"],
            "diff_avg_scored"        : sh["avg_goals_scored"]  - sa["avg_goals_scored"],
            "diff_avg_conceded"      : sh["avg_goals_conceded"]- sa["avg_goals_conceded"],
            "diff_form"              : sh["form_points"]       - sa["form_points"],
            "h2h_home_win_rate"      : h2h["h2h_home_win_rate"],
            "h2h_draw_rate"          : h2h["h2h_draw_rate"],
            "h2h_n"                  : h2h["h2h_n"],
        }

        # Respetar el orden exacto de columnas usado en entrenamiento
        X_raw = pd.DataFrame([record])[feature_cols]
        X_sc  = scaler.transform(X_raw)

        # ── Predicción ────────────────────────────────────────────────
        proba   = model.predict_proba(X_sc)[0]      # array de probabilidades
        classes = model.classes_                     # ["A", "D", "H"] o similar

        prob_map = dict(zip(classes, proba))

        probs = {
            "H": round(prob_map.get("H", 0.0), 4),
            "D": round(prob_map.get("D", 0.0), 4),
            "A": round(prob_map.get("A", 0.0), 4),
        }

        # ── Info H2H para mostrar en UI ───────────────────────────────
        h2h_rows = df[
            ((df["team_home"] == team_home) & (df["team_away"] == team_away)) |
            ((df["team_home"] == team_away) & (df["team_away"] == team_home))
        ].copy()

        h2h_info = {
            "n_matches"       : h2h["h2h_n"],
            "home_win_rate"   : round(h2h["h2h_home_win_rate"] * 100, 1),
            "draw_rate"       : round(h2h["h2h_draw_rate"]     * 100, 1),
            "away_win_rate"   : round((1 - h2h["h2h_home_win_rate"] - h2h["h2h_draw_rate"]) * 100, 1),
            "home_stats"      : sh,
            "away_stats"      : sa,
            "recent_h2h"      : h2h_rows.tail(5)[["team_home", "team_away", "goals_home",
                                                    "goals_away", "result"]].to_dict("records")
                                if not h2h_rows.empty else [],
        }

        return probs, h2h_info

    except Exception as e:
        return None, {"error": str(e)}
