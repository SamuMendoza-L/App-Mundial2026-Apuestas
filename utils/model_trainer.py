"""
utils/model_trainer.py
───────────────────────
Ingeniería de features y entrenamiento del modelo de clasificación.

Modelo: Random Forest Classifier (scikit-learn)
  - Predice 3 clases: H (Local gana) / D (Empate) / A (Visitante gana)
  - Usa .predict_proba() para obtener las 3 probabilidades

Features calculadas por equipo (media de últimos N partidos):
  - win_rate, draw_rate, loss_rate
  - avg_goals_scored, avg_goals_conceded
  - form_points  (puntos de forma reciente, últimos 5 partidos)
  - h2h_win_rate, h2h_draw_rate  (historial directo entre los dos equipos)
"""

import numpy as np
import pandas as pd
from sklearn.ensemble          import RandomForestClassifier
from sklearn.linear_model      import LogisticRegression
from sklearn.preprocessing     import StandardScaler, LabelEncoder
from sklearn.model_selection   import train_test_split
from sklearn.metrics           import classification_report
from sklearn.pipeline          import Pipeline


# ══════════════════════════════════════════════════════════════════════
#  PARÁMETROS CONFIGURABLES
# ══════════════════════════════════════════════════════════════════════
MIN_MATCHES_REQUIRED = 3    # partidos mínimos por equipo para incluirlo en el entrenamiento
RECENT_FORM_N        = 5    # últimos N partidos para calcular la "forma reciente"
RANDOM_STATE         = 42
# ══════════════════════════════════════════════════════════════════════


def _team_stats(df: pd.DataFrame, team: str) -> dict:
    """
    Calcula estadísticas históricas globales de un equipo
    mirando tanto sus partidos como local y como visitante.
    """
    # Partidos como local
    home = df[df["team_home"] == team].copy()
    home["scored"]    = home["goals_home"]
    home["conceded"]  = home["goals_away"]
    home["win"]       = (home["result"] == "H").astype(int)
    home["draw"]      = (home["result"] == "D").astype(int)
    home["loss"]      = (home["result"] == "A").astype(int)

    # Partidos como visitante
    away = df[df["team_away"] == team].copy()
    away["scored"]    = away["goals_away"]
    away["conceded"]  = away["goals_home"]
    away["win"]       = (away["result"] == "A").astype(int)
    away["draw"]      = (away["result"] == "D").astype(int)
    away["loss"]      = (away["result"] == "H").astype(int)

    all_matches = pd.concat(
        [home[["scored", "conceded", "win", "draw", "loss"]],
         away[["scored", "conceded", "win", "draw", "loss"]]],
        ignore_index=True,
    )

    n = len(all_matches)
    if n == 0:
        return {
            "win_rate": 0.33, "draw_rate": 0.33, "loss_rate": 0.34,
            "avg_goals_scored": 1.0, "avg_goals_conceded": 1.0,
            "form_points": 1.5, "n_matches": 0,
        }

    # Forma reciente (últimos RECENT_FORM_N partidos)
    recent = all_matches.tail(RECENT_FORM_N)
    form_points = (recent["win"].sum() * 3 + recent["draw"].sum() * 1) / max(len(recent), 1)

    return {
        "win_rate"          : all_matches["win"].mean(),
        "draw_rate"         : all_matches["draw"].mean(),
        "loss_rate"         : all_matches["loss"].mean(),
        "avg_goals_scored"  : all_matches["scored"].mean(),
        "avg_goals_conceded": all_matches["conceded"].mean(),
        "form_points"       : form_points,
        "n_matches"         : n,
    }


def _h2h_stats(df: pd.DataFrame, team_home: str, team_away: str) -> dict:
    """
    Historial directo (Head-to-Head) entre dos equipos específicos.
    Considera ambas direcciones (A vs B y B vs A).
    """
    mask = (
        ((df["team_home"] == team_home) & (df["team_away"] == team_away)) |
        ((df["team_home"] == team_away) & (df["team_away"] == team_home))
    )
    h2h = df[mask].copy()

    if len(h2h) == 0:
        return {"h2h_home_win_rate": 0.33, "h2h_draw_rate": 0.33, "h2h_n": 0}

    # Desde la perspectiva de team_home
    home_wins = (
        ((h2h["team_home"] == team_home) & (h2h["result"] == "H")) |
        ((h2h["team_away"] == team_home) & (h2h["result"] == "A"))
    ).sum()
    draws     = (h2h["result"] == "D").sum()
    n         = len(h2h)

    return {
        "h2h_home_win_rate": home_wins / n,
        "h2h_draw_rate"    : draws / n,
        "h2h_n"            : n,
    }


def build_features(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.Series]:
    """
    Construye la matriz de features X y el vector objetivo y
    para cada partido en el DataFrame.
    """
    records = []

    for idx, row in df.iterrows():
        th = row["team_home"]
        ta = row["team_away"]

        # Estadísticas calculadas sobre partidos ANTERIORES a este
        # (evita data leakage usando el índice de filas)
        past = df.loc[:idx - 1] if idx > 0 else df.iloc[0:0]

        sh  = _team_stats(past if not past.empty else df, th)
        sa  = _team_stats(past if not past.empty else df, ta)
        h2h = _h2h_stats( past if not past.empty else df, th, ta)

        rec = {
            # Features del equipo local
            "home_win_rate"          : sh["win_rate"],
            "home_draw_rate"         : sh["draw_rate"],
            "home_loss_rate"         : sh["loss_rate"],
            "home_avg_scored"        : sh["avg_goals_scored"],
            "home_avg_conceded"      : sh["avg_goals_conceded"],
            "home_form"              : sh["form_points"],
            # Features del equipo visitante
            "away_win_rate"          : sa["win_rate"],
            "away_draw_rate"         : sa["draw_rate"],
            "away_loss_rate"         : sa["loss_rate"],
            "away_avg_scored"        : sa["avg_goals_scored"],
            "away_avg_conceded"      : sa["avg_goals_conceded"],
            "away_form"              : sa["form_points"],
            # Diferencias (capturan ventaja relativa)
            "diff_win_rate"          : sh["win_rate"]          - sa["win_rate"],
            "diff_avg_scored"        : sh["avg_goals_scored"]  - sa["avg_goals_scored"],
            "diff_avg_conceded"      : sh["avg_goals_conceded"]- sa["avg_goals_conceded"],
            "diff_form"              : sh["form_points"]       - sa["form_points"],
            # Historial directo
            "h2h_home_win_rate"      : h2h["h2h_home_win_rate"],
            "h2h_draw_rate"          : h2h["h2h_draw_rate"],
            "h2h_n"                  : h2h["h2h_n"],
        }
        records.append(rec)

    X = pd.DataFrame(records)
    y = df["result"].values
    return X, pd.Series(y)


def train_model(df: pd.DataFrame):
    """
    Entrena el modelo Random Forest y devuelve:
        model, scaler, label_encoder, feature_cols, classification_report_str
    Devuelve (None, …) si no hay datos suficientes.
    """
    try:
        if len(df) < MIN_MATCHES_REQUIRED * 2:
            return None, None, None, None, "Datos insuficientes para entrenar."

        X, y = build_features(df)

        # Eliminar filas con NaN en features
        mask = X.notna().all(axis=1)
        X, y = X[mask], y[mask]

        if len(X) < 10:
            return None, None, None, None, "Muy pocos partidos válidos para entrenar."

        feature_cols = X.columns.tolist()

        # Escalado
        scaler = StandardScaler()
        X_sc   = scaler.fit_transform(X)

        # Split
        test_size = 0.2 if len(X) >= 20 else 0.1
        X_train, X_test, y_train, y_test = train_test_split(
            X_sc, y, test_size=test_size, random_state=RANDOM_STATE, stratify=y
            if len(np.unique(y)) > 1 else None
        )

        # Modelo
        model = RandomForestClassifier(
            n_estimators  = 200,
            max_depth     = 6,
            min_samples_split = 4,
            class_weight  = "balanced",
            random_state  = RANDOM_STATE,
            n_jobs        = -1,
        )
        model.fit(X_train, y_train)

        # Reporte
        y_pred  = model.predict(X_test)
        report  = classification_report(y_test, y_pred, zero_division=0)

        # LabelEncoder sólo para referencia de clases
        le = LabelEncoder()
        le.fit(["A", "D", "H"])

        return model, scaler, le, feature_cols, report

    except Exception as e:
        return None, None, None, None, f"Error durante el entrenamiento: {e}"
