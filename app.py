import os, math
import numpy as np
import pandas as pd
from flask import Flask, render_template, request, session, redirect, url_for, g
from translations import TRANSLATIONS, get_translation
from analytics import log_visit, get_analytics_data, close_db

# --- Bokeh ---
from bokeh.plotting import figure
from bokeh.embed import components
from bokeh.models import (
    ColumnDataSource, DataTable, TableColumn, NumberFormatter,
    HoverTool, Span, Div, CustomJS, Legend, LegendItem
)
from bokeh.layouts import column
from bokeh.palettes import Category10
from bokeh.resources import CDN

app = Flask(__name__,
            template_folder='frontend/templates',
            static_folder='frontend/static')
app.secret_key = 'tubitak-competence-portal-secret-key'

@app.context_processor
def inject_translations():
    """Inject translations into all templates."""
    lang = session.get('lang', 'en')
    return {
        't': TRANSLATIONS.get(lang, TRANSLATIONS['en']),
        'lang': lang
    }

@app.before_request
def before_request():
    """Log visitor before each request."""
    log_visit()

@app.teardown_appcontext
def teardown_db(exception):
    """Close database connection after request."""
    close_db(exception)

# -------------------------
# Data loading
# -------------------------
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

def load_and_clean(path):
    df = pd.read_excel(path, engine="openpyxl")
    df = df.rename(columns={
        "Ana Araştırma Alanı": "alan",
        "Alt Araştırma Alanı İsmi": "alt_alan",
        "Kalite P": "kp",
        "Hacim P": "hp"
    })
    df["kp"] = pd.to_numeric(df["kp"], errors="coerce")
    df["hp"] = pd.to_numeric(df["hp"], errors="coerce")
    return df.dropna(subset=["kp", "hp"]).reset_index(drop=True)

DF21 = load_and_clean(os.path.join(DATA_DIR, "TUBITAK-2021.xlsx"))
DF23 = load_and_clean(os.path.join(DATA_DIR, "TUBITAK-2023.xlsx"))

ANA_OPTIONS = sorted(
    set(DF21["alan"].dropna().astype(str)) |
    set(DF23["alan"].dropna().astype(str))
)

print("2021 kp_ort =", DF21["kp"].mean())
print("2021 hp_ort =", DF21["hp"].mean())

# -------------------------
# Helpers for random extra rows (demo)
# -------------------------
def add_random_rows_for_field(df, field, n=6, seed=None):
    df_copy = df.copy().reset_index(drop=True)
    rng = np.random.default_rng(seed)
    field_rows = df_copy[df_copy["alan"] == field]

    base_k = field_rows["kp"].mean() if not field_rows.empty else df_copy["kp"].mean()
    base_h = field_rows["hp"].mean() if not field_rows.empty else df_copy["hp"].mean()
    if np.isnan(base_k):
        base_k = df_copy["kp"].mean()
    if np.isnan(base_h):
        base_h = df_copy["hp"].mean()

    kp_samples = np.abs(rng.normal(loc=base_k, scale=max(1.0, base_k * 0.18), size=n))
    hp_samples = np.abs(rng.normal(loc=base_h, scale=max(1.0, base_h * 0.18), size=n))

    random_rows = []
    for i, (kp, hp) in enumerate(zip(kp_samples, hp_samples), start=1):
        random_rows.append({
            "alan": field,
            "alt_alan": f"RANDOM {i}",
            "kp": float(kp),
            "hp": float(hp),
        })

    return pd.concat([df_copy, pd.DataFrame(random_rows)], ignore_index=True)


# -----------------------------------------------------
# Main figure builder (one graph + 2 tables)
# -----------------------------------------------------
def create_bokeh(primary_df: pd.DataFrame,
                 secondary_df: pd.DataFrame,
                 field: str,
                 title: str,
                 add_random: bool = False,
                 random_seed: int | None = None,
                 t: dict = None):

    # Default to English translations if not provided
    if t is None:
        t = TRANSLATIONS['en']

    # Work on copies so globals never change
    p_df_full = primary_df.copy()
    s_df_full = secondary_df.copy()

    if add_random:
        p_df_full = add_random_rows_for_field(p_df_full, field, n=6, seed=random_seed)
        s_df_full = add_random_rows_for_field(s_df_full, field, n=3,
                                              seed=None if random_seed is None else random_seed + 1)

    # Filter for chosen field
    p_df = p_df_full[p_df_full["alan"] == field].copy().reset_index(drop=True)
    s_df = s_df_full[s_df_full["alan"] == field].copy().reset_index(drop=True)

    if p_df.empty:
        return "<script></script>", "<div style='padding:12px'>No data available for this field.</div>"

    # ---- Compute metrics for subfields ----
    p_df["mp"] = (p_df["kp"]**2 + p_df["hp"]**2) ** 0.5
    p_df = p_df.sort_values("mp", ascending=False).reset_index(drop=True)
    p_df["No"] = p_df.index + 1

    # Field-specific averages
    ort_k, ort_h = p_df["kp"].mean(), p_df["hp"].mean()
    tx, ty = 60 * 0.32, 40 * 0.32  # 32% target point

    # Global averages (whole dataset for this year)
    global_k = primary_df["kp"].mean()
    global_h = primary_df["hp"].mean()

    # ---- ColumnDataSources ----
    # Shared source for graph + subfield table
    src_sub = ColumnDataSource(p_df)
    # Context points (other year)
    src_ctx = ColumnDataSource(s_df) if not s_df.empty else ColumnDataSource(dict(kp=[], hp=[], alt_alan=[]))

    # Separate source for random universities
    src_univ = ColumnDataSource(dict(No=[], university=[], score=[]))

    # ---- Figure ----
    p = figure(
        width=800,
        height=550,
        x_range=(0, 60),
        y_range=(0, 40),
        title=title,
        tools="pan,wheel_zoom,box_zoom,reset,save,tap",
        active_scroll="wheel_zoom",
    )
    p.match_aspect = True
    p.xaxis.axis_label = t.get('quality_p', 'Quality P')
    p.yaxis.axis_label = t.get('volume_p', 'Volume P')
    p.toolbar_location = "above"
    p.title.align = "center"
    p.title.text_font_size = "16pt"

    # Lock axes so they never show negative values
    p.x_range.start = 0
    p.y_range.start = 0
    p.x_range.bounds = (0, None)  # lower bound 0, upper flexible
    p.y_range.bounds = (0, None)

    palette = Category10[10]
    p.grid.grid_line_dash = [6, 4]
    p.grid.grid_line_alpha = 0.35

    # Context points (secondary year)
    ctx_renderer = p.circle("kp", "hp",
             source=src_ctx,
             size=6,
             fill_alpha=0.15,
             fill_color=palette[1],
             line_color=None)

    # Main data points (subfields)
    glyph_points = p.circle("kp", "hp",
                            source=src_sub,
                            size=10,
                            fill_alpha=0.9,
                            fill_color=palette[2],
                            line_color="black",
                            line_width=1.0)

    # ---- Hover: show subfield details + highlight row in subfield table ----
    hover = HoverTool(
        tooltips=[
            (t.get('sub_field', 'Sub Field'), "@alt_alan"),
            (t.get('quality_p', 'Quality P'), "@kp{0.00}"),
            (t.get('volume_p', 'Volume P'), "@hp{0.00}"),
            ("MP", "@mp{0.00}"),
        ],
        renderers=[glyph_points],
        mode="mouse",
    )

    # On hover: set selected indices so subfield table highlights that row
    hover.callback = CustomJS(args=dict(src=src_sub), code=""" 
        const inds = cb_data.index['1d'].indices;
        if (inds && inds.length > 0) {
            src.selected.indices = inds.slice();
        }
    """)

    p.add_tools(hover)

    # ---- Guideline lines / arcs / mean / target / global ----
    # Main diagonal
    diag_renderer = p.line([0, 60], [0, 40],
           line_dash="dashed", line_width=2, color=palette[6])

    # Some golden guideline lines (same as before)
    p.line([0, 54], [0, 40], line_dash="dashed", line_width=1.2, color="goldenrod")
    p.line([0, 60], [0, 36], line_dash="dashed", line_width=1.2, color="goldenrod")
    p.line([tx, 54], [ty, 40], line_dash="dashed", line_width=1.6, color="green")
    p.line([tx, 60], [ty, 36], line_dash="dashed", line_width=1.6, color="green")

    # Arcs
    radii = [
        math.hypot(ort_k, ort_h),
        math.hypot(30.0, 20.0),
        math.hypot(47.5, 22.5),
        math.hypot(54.0, 36.0),
        math.hypot(tx, ty),
    ]
    for r in radii:
        if r and not math.isnan(r):
            p.arc(0, 0,
                  radius=r,
                  start_angle=0,
                  end_angle=math.pi / 2,
                  line_color="saddlebrown",
                  line_dash="dashed",
                  line_width=1)

    # Spans (target only - removed mean lines)
    p.add_layout(Span(location=ty, dimension="width", line_color="firebrick",
                      line_dash="dashed", line_width=1.5))
    p.add_layout(Span(location=tx, dimension="height", line_color="firebrick",
                      line_dash="dashed", line_width=1.5))

    # Mean / target / global average markers
    mean_src = ColumnDataSource(data=dict(kp=[ort_k], hp=[ort_h], label=["Mean (Ortalama)"]))

    target_src = ColumnDataSource(data=dict(kp=[tx], hp=[ty], label=["32% Target"]))

    global_src = ColumnDataSource(data=dict(kp=[global_k], hp=[global_h], label=["Average (All Fields)"]))

    mean_render = p.square('kp', 'hp', source=mean_src, size=12,
                           color="saddlebrown")

    target_render = p.circle('kp', 'hp', source=target_src, size=12,
                             color="firebrick")

    global_render = p.triangle('kp', 'hp', source=global_src, size=14,
                               color=palette[0])

    # Average line (All Fields)
    slope = global_h / global_k if global_k != 0 else 0
    avg_line_renderer = p.line([0, 60], [0, slope * 60],
           line_dash="dashed", color=palette[0], line_width=2)

    # Hover for mean/target/global
    hover_extra = HoverTool(
        tooltips=[
            ("Type", "@label"),
            ("Kalite P", "@kp{0.00}"),
            ("Hacim P", "@hp{0.00}"),
        ],
        renderers=[mean_render, target_render, global_render],
        mode="mouse",
    )
    p.add_tools(hover_extra)

    # Create legend items
    legend_items = [
        LegendItem(label=t.get('legend_field_data', 'Field data (this year)'), renderers=[glyph_points]),
        LegendItem(label=t.get('legend_context', 'Context (other year)'), renderers=[ctx_renderer]),
        LegendItem(label=t.get('legend_mean', 'Mean'), renderers=[mean_render]),
        LegendItem(label=t.get('legend_target', '32% Target'), renderers=[target_render]),
        LegendItem(label=t.get('legend_avg_all', 'Average (All Fields)'), renderers=[global_render]),
        LegendItem(label=t.get('legend_main_diag', 'Main diagonal'), renderers=[diag_renderer]),
        LegendItem(label=t.get('legend_avg_line', 'Average Line (All Fields)'), renderers=[avg_line_renderer]),
    ]

    # Create legend and place it outside the chart (right side)
    legend = Legend(items=legend_items, location="center", orientation="vertical", click_policy="hide")
    p.add_layout(legend, 'right')

    # ---- Subfield table ----
    sub_columns = [
        TableColumn(field="No", title="No."),
        TableColumn(field="alt_alan", title=t.get('sub_field', 'Sub Field')),
        TableColumn(field="kp", title=t.get('quality_p', 'Quality P'), formatter=NumberFormatter(format="0.00")),
        TableColumn(field="hp", title=t.get('volume_p', 'Volume P'), formatter=NumberFormatter(format="0.00")),
        TableColumn(field="mp", title="MP", formatter=NumberFormatter(format="0.00")),
    ]

    table_subfield = DataTable(
        source=src_sub,
        columns=sub_columns,
        width=750,
        height=260,
        sortable=True,
        selectable=True,
        index_position=None,
    )

    # ---- Random University table ----
    univ_columns = [
        TableColumn(field="No", title="No."),
        TableColumn(field="university", title="University"),
        TableColumn(field="score", title="Score", formatter=NumberFormatter(format="0.00")),
    ]

    table_univ = DataTable(
        source=src_univ,
        columns=univ_columns,
        width=750,
        height=260,
        sortable=True,
        index_position=None,
    )

    # ---- JS: whenever a point is SELECTED, generate 10 random universities ----
    univ_callback = CustomJS(args=dict(src_sub=src_sub, src_univ=src_univ), code="""
        const inds = cb_obj.indices;
        if (!inds || inds.length === 0) {
            return;
        }

        const N = 10;
        const names = [];
        const scores = [];
        for (let i = 0; i < N; i++) {
            names.push("University " + (i+1));
            // score between 50 and 100
            scores.push(50 + Math.random() * 50);
        }

        const order = scores.map((v, i) => [v, i]).sort((a, b) => b[0] - a[0]);

        const data = {No: [], university: [], score: []};
        for (let k = 0; k < N; k++) {
            const j = order[k][1];
            data.No.push(k + 1);
            data.university.push(names[j]);
            data.score.push(Number(scores[j].toFixed(2)));
        }

        src_univ.data = data;
        src_univ.change.emit();
    """)

    src_sub.selected.js_on_change("indices", univ_callback)

    # ---- Global average summary ----
    global_k_round = round(global_k, 2)
    global_h_round = round(global_h, 2)
    global_mp = round(math.hypot(global_k, global_h), 2)

    global_avg_label = t.get('global_avg_label', 'Global Average (All Fields)')
    quality_label = t.get('quality_p', 'Quality P')
    volume_label = t.get('volume_p', 'Volume P')
    global_summary_html = f"""
    <div style='font-size:15px; margin-top:12px; margin-bottom:8px; font-weight:600;
                background-color:#eef7ff; border-radius:6px; padding:10px;
                width:fit-content; box-shadow: 0 2px 6px rgba(0,0,0,0.06);'>
        <b>{global_avg_label}:</b>&nbsp;
        {quality_label} = {global_k_round} &nbsp; | &nbsp;
        {volume_label} = {global_h_round} &nbsp; | &nbsp;
        MP = {global_mp}
    </div>
    """
    global_summary_div = Div(text=global_summary_html)

    # Layout: GRAPH → SUBFIELD TABLE → UNIVERSITY TABLE → SUMMARY
    tables_column = column(
        table_subfield,
        table_univ,
        sizing_mode="scale_width",
    )

    layout = column(
        p,
        tables_column,
        global_summary_div,
        sizing_mode="scale_width",
    )

    script, div = components(layout)
    return script, div


# -------------------------
# Routes
# -------------------------
@app.route("/set-language/<lang>")
def set_language(lang):
    """Switch language and redirect back to the previous page."""
    if lang in ['en', 'tr']:
        session['lang'] = lang
    return redirect(request.referrer or url_for('home'))

@app.route("/")
def home():
    return render_template("home.html")

@app.route("/services", methods=["GET"])
def services():
    ana1 = request.args.get("ana1", ANA_OPTIONS[0])
    ana2 = request.args.get("ana2", ANA_OPTIONS[0])

    # random toggles kept for compatibility, but your current form doesn’t use them
    rand1 = request.args.get("rand1", "0") == "1"
    rand2 = request.args.get("rand2", "0") == "1"
    seed1 = request.args.get("seed1", None)
    seed2 = request.args.get("seed2", None)

    seed1 = int(seed1) if seed1 and seed1.isdigit() else None
    seed2 = int(seed2) if seed2 and seed2.isdigit() else None

    # Get current language translations
    lang = session.get('lang', 'en')
    t = TRANSLATIONS.get(lang, TRANSLATIONS['en'])

    # Create chart titles based on language
    title1 = t.get('chart_title_2021', '2021 – Main Field: {field}').format(field=ana1)
    title2 = t.get('chart_title_2023', '2023 – Main Field: {field}').format(field=ana2)

    script1, div1 = create_bokeh(
        DF21, DF23,
        ana1, title1,
        add_random=rand1, random_seed=seed1, t=t
    )
    script2, div2 = create_bokeh(
        DF23, DF21,
        ana2, title2,
        add_random=rand2, random_seed=seed2, t=t
    )

    return render_template(
        "index.html",
        ANA_OPTIONS=ANA_OPTIONS,
        ana1=ana1,
        ana2=ana2,
        bokeh_script1=script1,
        bokeh_div1=div1,
        bokeh_script2=script2,
        bokeh_div2=div2,
        bokeh_cdn=CDN.render()
    )

@app.route("/analytics")
def analytics():
    """Display visitor analytics dashboard."""
    data = get_analytics_data()
    return render_template("analytics.html", data=data)

if __name__ == "__main__":
    app.run(debug=False, host="0.0.0.0", port=8000)
