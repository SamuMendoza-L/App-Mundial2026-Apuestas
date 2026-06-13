# ⚽ Football Predictor — Guía de Inicio Rápido

## Estructura del Proyecto

```
football_predictor/
│
├── app.py                        ← Punto de entrada (ejecutar este archivo)
│
├── utils/
│   ├── __init__.py
│   ├── data_loader.py            ← ⭐ AQUÍ configuras las rutas de tus datasets
│   ├── preprocessor.py           ← Limpieza y unificación de datos
│   ├── model_trainer.py          ← Ingeniería de features + entrenamiento
│   ├── predictor.py              ← Predicción de partidos individuales
│   ├── ui_components.py          ← Componentes de interfaz
│   └── styles.py                 ← CSS personalizado
│
├── data/
│   └── historial_partidos.csv    ← Dataset de ejemplo incluido
│
├── requirements.txt
└── README.md
```

---

## Paso a Paso — Instalación y Ejecución

### 1. Requisitos previos
Asegúrate de tener **Python 3.10 o superior** instalado.
```bash
python --version
```

### 2. Crear entorno virtual (recomendado)
```bash
# En la carpeta del proyecto
python -m venv venv

# Activar en Windows
venv\Scripts\activate

# Activar en macOS / Linux
source venv/bin/activate
```

### 3. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 4. Ejecutar la aplicación
```bash
streamlit run app.py
```
La app abrirá automáticamente en tu navegador en `http://localhost:8501`

---

## Cómo Configurar tus Datasets Locales

### Opción A — Rutas automáticas (sin uploader)

Abre el archivo **`utils/data_loader.py`** y busca la sección marcada con:
```
>>> PEGA AQUÍ TUS RUTAS <<<
```

Edita el diccionario `DEFAULT_PATHS`:
```python
DEFAULT_PATHS: dict[str, str] = {
    "historial"     : "data/historial_partidos.csv",   # ← TU RUTA AQUÍ
    "estadisticas"  : "data/stats_equipos.xlsx",        # ← TU RUTA AQUÍ
    "calendario"    : "data/calendario_grupos.csv",     # ← TU RUTA AQUÍ
}
```

> Las rutas pueden ser **relativas** (desde la carpeta del proyecto) o **absolutas** (`C:/datos/archivo.csv`).

### Opción B — Subir archivos desde el navegador
Deja `DEFAULT_PATHS = {}` y usa el uploader en el panel lateral de la app.

---

## Columnas Esperadas en tus Datasets

El sistema reconoce automáticamente muchos nombres de columnas. Los principales:

| Columna canónica | Nombres que reconoce automáticamente |
|---|---|
| `date`         | date, fecha, match_date, game_date |
| `team_home`    | team_home, home_team, local, equipo_local, hometeam |
| `team_away`    | team_away, away_team, visitante, equipo_visitante, awayteam |
| `goals_home`   | goals_home, goles_local, home_goals, fthg, hg, score_home |
| `goals_away`   | goals_away, goles_visitante, away_goals, ftag, ag, score_away |

> Si tus columnas tienen otros nombres, agrégalos en el diccionario `COLUMN_ALIASES` dentro de **`utils/preprocessor.py`**.

---

## Dataset de Ejemplo

En la carpeta `data/` encontrarás `historial_partidos.csv` con 30 partidos de muestra de la Liga española. Úsalo para probar la app antes de subir tus datos reales.

---

## Compatibilidad de Archivos

| Formato | Soporte |
|---|---|
| `.csv` | ✅ Completo |
| `.xlsx` | ✅ Completo (requiere `openpyxl`) |
| `.xls` | ✅ Completo (requiere `xlrd`) |

---

## Solución de Problemas Comunes

**"No se pudo entrenar el modelo"**
→ El dataset necesita al menos 10–20 partidos con resultados completos.

**"No hay equipos disponibles"**
→ Verifica que las columnas de equipos tengan los nombres esperados o agrégalos en `COLUMN_ALIASES`.

**"Error leyendo el archivo"**
→ Asegúrate de que el CSV use codificación UTF-8. En Excel: *Guardar como* → *CSV UTF-8*.
