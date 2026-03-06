# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a Flask-based web application for visualizing TÜBİTAK (Turkish Scientific and Technological Research Council) research data from 2021 and 2023. The application compares research field metrics (Kalite P / Quality and Hacim P / Volume) across different research areas at Ostim Technical University.

## Commands

**Run the application:**
```bash
source venv/bin/activate
python app.py
```
The server runs on http://0.0.0.0:8000

**Install dependencies (if venv needs recreation):**
```bash
python -m venv venv
source venv/bin/activate
pip install flask pandas openpyxl bokeh numpy
```

## Architecture

### Data Flow
1. Excel files in `data/` (TUBITAK-2021.xlsx, TUBITAK-2023.xlsx) contain research metrics
2. `app.py` loads and cleans data at startup using pandas
3. Bokeh generates interactive scatter plots with hover tools, data tables, and statistical markers
4. Flask renders templates with embedded Bokeh components

### Key Components

**app.py** - Main Flask application
- `load_and_clean()` - Standardizes column names (Turkish→English abbreviations: alan, alt_alan, kp, hp)
- `create_bokeh()` - Builds interactive visualization with:
  - Scatter plot comparing Kalite P (x-axis) vs Hacim P (y-axis)
  - Quarter-circle arcs at key percentile markers (32%, 50%, 75%, 90%)
  - Interactive DataTable linked to plot points
  - CustomJS callbacks for point selection → university ranking display
- Routes: `/` (home), `/services` (visualization with field selectors)

**code/grafikleri.py** - Standalone matplotlib script for static chart generation (not used by web app)

### Flask Template Location
Templates are in `frontend/templates/` but Flask's default is `templates/`. The app currently expects:
- `home.html` - Landing page
- `index.html` - Services page (referenced but may need creation)

### Visualization Terminology
- **Kalite P (KP)** - Quality metric (0-60 range)
- **Hacim P (HP)** - Volume metric (0-40 range)
- **MP** - Combined metric: sqrt(KP² + HP²)
- **Ana Alan** - Main research field
- **Alt Alan** - Sub-research field

## Data Schema

Excel columns expected:
- `Ana Araştırma Alanı` → `alan` (main research field)
- `Alt Araştırma Alanı İsmi` → `alt_alan` (sub-field name)
- `Kalite P` → `kp` (quality score)
- `Hacim P` → `hp` (volume score)
