"""
utils/preprocessor.py
──────────────────────
Unifica y limpia los DataFrames crudos provenientes de distintos datasets.

Estrategia de columnas:
  El sistema intenta mapear automáticamente los nombres de columnas más
  comunes hacia un esquema canónico.  Si tus columnas tienen nombres
  distintos, agrégalos al diccionario  COLUMN_ALIASES  al final de este
  archivo sin tocar ningún otro código.
"""

import re
import pandas as pd
import numpy as np

# ══════════════════════════════════════════════════════════════════════
#  ALIAS DE COLUMNAS — añade aquí los nombres que usan tus datasets
#  Formato:  "nombre_canónico": ["alias_1", "alias_2", …]
# ══════════════════════════════════════════════════════════════════════
COLUMN_ALIASES: dict[str, list[str]] = {
    "date":        ["date", "fecha", "match_date", "game_date", "dt", "datetime"],
    "team_home":   ["team_home", "home_team", "local", "home", "equipo_local",
                    "team1", "hometeam", "home team name"],
    "team_away":   ["team_away", "away_team", "visitante", "away", "equipo_visitante",
                    "team2", "awayteam", "away team name"],
    "goals_home":  ["goals_home", "goles_local", "home_goals", "fthg", "hg",
                    "score_home", "home_score", "goleslocal", "home team goals"],
    "goals_away":  ["goals_away", "goles_visitante", "away_goals", "ftag", "ag",
                    "score_away", "away_score", "golesvisitante", "away team goals"],
    # Columnas opcionales de stats — si existen se usan; si no, se calculan
    "shots_home":  ["shots_home", "hs", "home_shots"],
    "shots_away":  ["shots_away", "as", "away_shots"],
    "possession_home": ["possession_home", "poss_home", "posesion_local"],
    "possession_away": ["possession_away", "poss_away", "posesion_visitante"],
}
# ══════════════════════════════════════════════════════════════════════


def _normalize_col(col: str) -> str:
    """Pasa a minúsculas y elimina espacios / caracteres especiales."""
    return re.sub(r"[^a-z0-9_]", "_", col.strip().lower())


def _map_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Renombra las columnas del DataFrame al esquema canónico usando COLUMN_ALIASES.
    Ignora las columnas que no coincidan con ningún alias.
    """
    norm_cols = {_normalize_col(c): c for c in df.columns}
    rename_map: dict[str, str] = {}

    for canonical, aliases in COLUMN_ALIASES.items():
        for alias in aliases:
            alias_norm = _normalize_col(alias)
            if alias_norm in norm_cols and canonical not in rename_map.values():
                rename_map[norm_cols[alias_norm]] = canonical
                break

    return df.rename(columns=rename_map)


def _derive_result(row: pd.Series) -> str:
    """Calcula el resultado del partido desde el punto de vista del equipo local."""
    try:
        gh, ga = float(row["goals_home"]), float(row["goals_away"])
        if gh > ga:
            return "H"   # Home win
        elif gh < ga:
            return "A"   # Away win
        else:
            return "D"   # Draw
    except Exception:
        return np.nan


def build_master_dataset(raw_data: dict[str, pd.DataFrame]) -> pd.DataFrame | None:
    """
    Une todos los DataFrames en uno solo.

    Pasos:
      1. Mapear columnas a esquema canónico en cada dataset.
      2. Concatenar verticalmente todos los que tengan al menos
         team_home + team_away + goals_home + goals_away.
      3. Intentar hacer LEFT JOIN de estadísticas adicionales si
         algún dataset sólo tiene columnas de stats (sin goles).
      4. Limpiar nulos, duplicados y normalizar nombres de equipos.
      5. Derivar la columna 'result' y calcular features de historial.
    """
    if not raw_data:
        return None

    REQUIRED = {"team_home", "team_away", "goals_home", "goals_away"}

    match_frames   = []   # Datasets con resultados de partidos
    stats_frames   = []   # Datasets con solo estadísticas (sin goles)

    for name, df in raw_data.items():
        df = _map_columns(df.copy())
        present = set(df.columns)

        if REQUIRED.issubset(present):
            match_frames.append(df)
        elif {"team_home", "team_away"}.issubset(present):
            # Podría ser un calendario o tabla de stats complementaria
            stats_frames.append(df)
        else:
            # Dataset sin columnas suficientes — intentar igualmente
            # (podría tener alias no registrados)
            match_frames.append(df)

    if not match_frames:
        return None

    # ── Concatenar DataFrames de partidos ─────────────────────────────
    master = pd.concat(match_frames, ignore_index=True, sort=False)

    # ── Asegurar columnas mínimas ─────────────────────────────────────
    for col in ["goals_home", "goals_away"]:
        if col in master.columns:
            master[col] = pd.to_numeric(master[col], errors="coerce")

    master.dropna(subset=["team_home", "team_away", "goals_home", "goals_away"],
                  inplace=True)

    # ── Normalizar nombres de equipos ─────────────────────────────────
    for col in ["team_home", "team_away"]:
        master[col] = (master[col]
                       .astype(str)
                       .str.strip()
                       .str.title())

    # ── Parsear fecha ─────────────────────────────────────────────────
    if "date" in master.columns:
        master["date"] = pd.to_datetime(master["date"], errors="coerce", dayfirst=True)
        master.sort_values("date", inplace=True, na_position="last")

    # ── Eliminar duplicados ───────────────────────────────────────────
    dup_cols = [c for c in ["date", "team_home", "team_away"] if c in master.columns]
    if dup_cols:
        master.drop_duplicates(subset=dup_cols, inplace=True)

    master.reset_index(drop=True, inplace=True)

    # ── Derivar resultado ─────────────────────────────────────────────
    master["result"] = master.apply(_derive_result, axis=1)
    master.dropna(subset=["result"], inplace=True)

    # ── Unir stats adicionales si existen ────────────────────────────
    for sdf in stats_frames:
        sdf = _map_columns(sdf.copy())
        merge_cols = [c for c in ["team_home", "team_away", "date"] if c in sdf.columns]
        new_cols   = [c for c in sdf.columns if c not in master.columns and c not in merge_cols]
        if merge_cols and new_cols:
            try:
                master = master.merge(sdf[merge_cols + new_cols],
                                      on=merge_cols, how="left")
            except Exception:
                pass  # Si falla el join, continuar sin esas columnas

    return master
