import os, json
from urllib.parse import urlsplit
import secrets
import sqlite3
from functools import lru_cache
from pathlib import Path
import pandas as pd
from flask import Flask, render_template, request, session, redirect, url_for, g
from translations import TRANSLATIONS, get_translation
from comparison import (TEXT as COMPARISON_TEXT, CHARTS_2026, REPORT_2026, FIELDS_2026,
                        build_rows, change_chart, compare_2026)
from explore import TEXT as EXPLORE_TEXT, RANKINGS_TEXT, build_data, display_name, explore_charts, university_key
from theme import THEME
from services import SERVICES_TEXT, services_charts
from analytics import log_visit, get_analytics_data, close_db

# --- Bokeh ---
from bokeh.plotting import figure
from bokeh.embed import components
from bokeh.models import ColumnDataSource, Span
from bokeh.resources import CDN

app = Flask(__name__,
            template_folder='frontend/templates',
            static_folder='frontend/static')
credentials = os.environ.get("CREDENTIALS_DIRECTORY")
app.secret_key = (
    (Path(credentials) / "session-key").read_text().strip() if credentials
    else secrets.token_hex(32)
)
app.config.update(SESSION_COOKIE_SECURE=True, SESSION_COOKIE_SAMESITE="Lax")

@app.template_filter("score")
def format_score(value):
    """Two decimals, with a comma in Turkish."""
    formatted = f"{value:.2f}"
    return formatted.replace(".", ",") if session.get("lang") == "tr" else formatted


app.add_template_filter(lambda name: display_name(university_key(name)), "university")


@app.context_processor
def inject_translations():
    """Inject translations into all templates."""
    lang = session.get('lang', 'en')
    return {
        't': TRANSLATIONS.get(lang, TRANSLATIONS['en']),
        'lang': lang,
        'comparison_nav': COMPARISON_TEXT[lang]['nav'],
        'explore_nav': EXPLORE_TEXT[lang]['nav'],
        'rankings_nav': RANKINGS_TEXT[lang]['nav']
    }

@app.after_request
def record_page_visit(response):
    if response.status_code == 200:
        try:
            log_visit()
        except sqlite3.Error:
            app.logger.exception("Could not record page visit")
    return response

@app.teardown_appcontext
def teardown_db(exception):
    """Close database connection after request."""
    close_db(exception)

# -------------------------
# Data loading
# -------------------------
DATA_DIR = os.path.join(os.path.dirname(__file__), "data")

def results_query(sql, parameters=()):
    from contextlib import closing

    database = Path(DATA_DIR, "competence-results.sqlite3").resolve().as_uri()
    with closing(sqlite3.connect(database + "?mode=ro", uri=True)) as db:
        return db.execute(sql, parameters).fetchall()


def field_results(year):
    return [json.loads(payload) for (payload,) in results_query(
        "SELECT payload FROM field_results WHERE year = ? ORDER BY position", (year,))]


def university_lists_2026():
    from collections import defaultdict

    rows = field_results(2026)
    medians = {(r["field"], r["label"]): r for r in rows}
    universities = defaultdict(list)
    for field, label, name, quality, volume in results_query(
        "SELECT field, subfield, university, quality, volume "
        "FROM university_results_2026 ORDER BY university"
    ):
        row = medians[(field, label)]
        if quality > row["quality"] and volume > row["volume"]:
            universities[(field, label)].append(dict(name=name, quality=quality, volume=volume))
    return [dict(r, above_both=universities[(r["field"], r["label"])]) for r in rows]


DF21 = pd.DataFrame(field_results(2021))
DF23 = pd.DataFrame(field_results(2023))
FIELDS_2021 = sorted(DF21["alan"].dropna().unique())
FIELDS_2023 = sorted(DF23["alan"].dropna().unique())
UNIV_LOOKUP = {label: json.loads(payload) for label, payload in
               results_query("SELECT label, payload FROM rankings_2021")}

# -------------------------
# Alternate labels found in the 2021 and 2023 workbooks.
RANKING_ALIASES = {
    "Acil ve Yoğun Bakım": "Temel ve Klinik Tıp Bilimleri: Acil ve Yoğun Bakım",
    "Akciğer ve Solunum": "Temel ve Klinik Tıp Bilimleri: Akciğer ve Solunum",
    "Akışkan Dinamiği": "Akışkan Dinamiği ve Isı/Kütle Transferi",
    "Akışkan Gücü": "Akışkan Gücü, Dinamiği ve Akışkan Makineleri",
    "Akışkanlar Dinamiği ve Isı/Kütle Transferi": "Akışkan Dinamiği ve Isı/Kütle Transferi",
    "Analitik Kimya": "Analitik Kimya ve Spektroskopi",
    "Arıtma Tek": "Arıtma Teknolojileri",
    "Atomik Moleküler": "Atomik, Moleküler Fizik ve Optik",
    "Beslenme Diyetetik": "Beslenme, Diyetetik ve Sağlık",
    "Biyomedikal Ekipman Tek": "Biyomedikal Ekipman Teknolojileri",
    "Deniz Araçları": "Deniz Araçları İmalatı ve Teknolojileri",
    "Deniz Bil": "Deniz Bilimleri",
    "Elektrik Güç Dönüşümü": "Elektrik, Güç Dönüşümü, Elektrik İletim ve Dağıtımı",
    "Elektrik, Güç Dönüşümü, Elektrik İletimi ve Dağıtımı": "Elektrik, Güç Dönüşümü, Elektrik İletim ve Dağıtımı",
    "Elektrikli ve Hibrit": "Elektrikli ve Hibrit Araç Teknolojileri",
    "Fabrika Otomasyon": "Fabrika Otomasyon Sistemleri ve Endüstriyel Robotlar",
    "Fizikokimya": "Fizikokimya ve Teorik Kimya",
    "Gel. İmalat Tek.": "Geleneksel İmalat Teknolojileri",
    "Genişbant Tek": "Genişbant Teknolojileri",
    "Hava Araçları": "Hava Araçları Tasarımı, Testi ve Performansı",
    "İçten Yanmalı MT": "İçten Yanmalı Motor Teknolojileri",
    "İnşaat Müh": "İnşaat Mühendisliği",
    "İstatistiksel DOF": "İstatistiksel ve Doğrusal Olmayan Fizik",
    "Kömür": "Fosil Yakıtlar: Kömür",
    "Kuantum": "Kuantum Teknolojileri",
    "Madencilik": "Madencilik Teknolojileri",
    "Makine Tasarım ve İmalat": "Makine Tasarım ve İmalatı",
    "Modelleme ve Sim": "Modelleme ve Simülasyon",
    "Ormancılık": "Ormancılık, Orman Müh. ve Orman Endüstri Müh.",
    "Otomotiv Malzeme": "Otomotiv Malzeme Teknolojileri",
    "Parçacık ve Nükleer": "Parçacık ve Nükleer Fizik",
    "Proses Kimyası": "Proses Kimyası ve Teknolojisi",
    "Rüzgar Enerjisi": "Rüzgâr Enerjisi",
    "Sağlık Hizmetleri": "Sağlık Hizmetleri ve Epidemiyoloji",
    "Tekstil Müh": "Tekstil Mühendisliği ve Teknolojileri",
    "Temel ve Klinik Tıp Bilimleri: Embriyoloji": "Embriyoloji",
    "Temel ve Klinik Tıp Bilimleri: Gastroentroloji": "Temel ve Klinik Tıp Bilimleri: Gastroenteroloji",
    "Temel ve Klinik Tıp Bilimleri: İlaç": "İlaç",
    "Temel ve Klinik Tıp Bilimleri: KBB": "Temel ve Klinik Tıp Bilimleri: Kulak, Burun ve Boğaz",
    "Uydu ve Fırlatma Tek": "Uydu ve Fırlatma Teknolojileri",
    "Uzay ve Gezegen": "Uzay ve Gezegen Bilimi",
    "Yoğun Madde": "Yoğun Madde Fiziği",
}
RANKING_KEYS = {name.casefold(): name for name in UNIV_LOOKUP}


TUBITAK_METHOD = "https://tubitak.gov.tr/tr/kurumsal/politikalar/universitelerin-alan-bazli-yetkinlik-analizi"
TUBITAK_2021_REPORT = "https://tubitak.gov.tr/sites/default/files/2023-09/2021_universitelerin_alan_bazli_yetkinlik_analizi.pdf"
TUBITAK_2023_REPORT = "https://tubitak.gov.tr/sites/default/files/2025-01/2023-Yetkinlik-Rapor-V11.pdf"
report_rows = results_query("SELECT label, page, universities FROM report_2023")
REPORT_PAGES_2023 = {label: page for label, page, _ in report_rows}
REPORT_UNIVERSITIES_2023 = {label: json.loads(names) for label, _, names in report_rows if names}
REPORT_FIELDS_WITHOUT_FIGURE = {field: json.loads(payload) for field, payload in
                                results_query("SELECT field, payload FROM footnotes_2023")}


# -------------------------
# Routes
# -------------------------
@app.route("/set-language/<lang>")
def set_language(lang):
    """Switch language and redirect back to the previous page."""
    if lang in ['en', 'tr']:
        session['lang'] = lang
    fallback = url_for('home')
    referrer = request.referrer or ''
    if referrer.startswith(request.host_url):
        try:
            target = urlsplit(referrer)
        except ValueError:
            return redirect(fallback)
        if target.path in {fallback, url_for('services'), url_for('analytics'), url_for('methodology'), url_for('coverage'), url_for('explore'), url_for('rankings'), url_for('universities_2026'), url_for('ostim_2026')}:
            return redirect(target.path + ('?' + target.query if target.query else ''))
    return redirect(fallback)

@app.route("/")
def home():
    return render_template("home.html", **year_charts_context([2026]))


@app.route("/coverage")
def coverage():
    text = COMPARISON_TEXT[session.get("lang", "en")]
    rows = build_rows(DF21, DF23, RANKING_ALIASES, REPORT_PAGES_2023,
                      REPORT_UNIVERSITIES_2023, REPORT_FIELDS_WITHOUT_FIGURE, TUBITAK_2023_REPORT)
    fields = sorted({row["field"] for row in rows})
    selected = request.args.get("field", "")
    if selected and selected not in fields:
        return redirect(url_for("coverage"))
    visible = [row for row in rows if not selected or row["field"] == selected]
    official_rows = field_results(2026)
    comparison26 = compare_2026(official_rows, rows, RANKING_ALIASES, selected)
    regions = ostim_quadrants(official_rows)
    script, div = change_chart(visible, comparison26, text)
    summary = text["count"].format(total=len(visible),
                                   matched=sum(row["match"] == "matched" for row in visible),
                                   lists=sum(row["status"] == "list" for row in visible))
    return render_template("coverage.html", c=text, rows=visible, fields=fields,
                           selected=selected, summary=summary, chart_script=script,
                           chart_div=div, bokeh_cdn=CDN.render(),
                           report21=TUBITAK_2021_REPORT, report23=TUBITAK_2023_REPORT,
                           report26=REPORT_2026, charts26=CHARTS_2026, comparison26=comparison26,
                           ostim_regions=list(regions.values()))


@lru_cache(maxsize=1)
def explore_data():
    history = build_rows(DF21, DF23, RANKING_ALIASES, REPORT_PAGES_2023,
                         REPORT_UNIVERSITIES_2023, REPORT_FIELDS_WITHOUT_FIGURE, TUBITAK_2023_REPORT)
    scores = results_query("SELECT field, subfield, university, quality, volume "
                           "FROM university_results_2026 ORDER BY university")
    return build_data(history, field_results(2026), scores, UNIV_LOOKUP,
                      lambda label: RANKING_KEYS.get(RANKING_ALIASES.get(label, label).casefold()),
                      REPORT_UNIVERSITIES_2023, RANKING_ALIASES)


@app.route("/explore")
def explore():
    text = EXPLORE_TEXT[session.get("lang", "en")]
    script, (div_sub, div_uni) = explore_charts(text)
    return render_template("explore.html", x=text, data=explore_data(), chart_script=script,
                           div_sub=div_sub, div_uni=div_uni, bokeh_cdn=CDN.render())


@app.route("/rankings")
def rankings():
    lang = session.get("lang", "en")
    return render_template("rankings.html", x={**EXPLORE_TEXT[lang], **RANKINGS_TEXT[lang]},
                           data=explore_data())


def ostim_quadrants(official_rows):
    regions = {(True, True): [], (False, True): [], (False, False): [], (True, False): []}
    for row in official_rows:
        if row["ostim"] is not None:
            quality, volume = row["ostim"]
            regions[quality > row["quality"], volume > row["volume"]].append(row)
    return regions


@app.route("/ostim-2026")
def ostim_2026():
    regions = list(ostim_quadrants(field_results(2026)).values())
    tr = session.get("lang") == "tr"
    colors = ["#21804d", "#2469a0", "#687786", "#b26d26"]
    labels = [f"{i}. Bölge" if tr else f"Quadrant {i}" for i in range(1, 5)]
    counts = [len(group) for group in regions]
    scatter = figure(height=500, sizing_mode="stretch_width",
                     title="OSTİM puanlarının alan ortancalarından farkı" if tr else "OSTİM scores relative to field medians",
                     tools="pan,wheel_zoom,box_zoom,reset", active_scroll=None, active_drag=None)
    scatter.xaxis.axis_label = "Kalite puanı farkı" if tr else "Quality score difference"
    scatter.x_range.range_padding = .50
    scatter.yaxis.axis_label = "Hacim puanı farkı" if tr else "Volume score difference"
    for dimension in ("height", "width"):
        scatter.add_layout(Span(location=0, dimension=dimension, line_color="#64748b", line_dash="dashed"))
    renderers = []
    for region, (label, color, group) in enumerate(zip(labels, colors, regions)):
        source = ColumnDataSource(dict(
            label=[r["label"] for r in group],
            q=[r["ostim"][0] for r in group], v=[r["ostim"][1] for r in group],
            mq=[r["quality"] for r in group], mv=[r["volume"] for r in group],
            dq=[r["ostim"][0]-r["quality"] for r in group],
            dv=[r["ostim"][1]-r["volume"] for r in group]))
        renderers.append(scatter.scatter("dq", "dv", source=source, color=color, size=11,
                                         legend_label=label, nonselection_alpha=1))
    legend = scatter.legend[0]
    scatter.center.remove(legend)
    legend.orientation = "horizontal"
    legend.location = "center"
    legend.click_policy = "hide"
    scatter.add_layout(legend, "below")
    bars = figure(x_range=labels, y_range=(0, max(counts)+3), height=290,
                  sizing_mode="stretch_width", toolbar_location=None,
                  title="Bölgelere göre alt alan sayısı" if tr else "Subfield counts by quadrant")
    bars.vbar(x=labels, top=counts, width=.55, color=colors)
    bars.text(x=labels, y=counts, text=list(map(str,counts)), text_align="center", y_offset=-8)
    bars.yaxis.axis_label = "Alt alan sayısı" if tr else "Number of subfields"
    script, (scatter_div, bars_div) = components((scatter, bars), theme=THEME)
    return render_template("ostim_dashboard.html", ostim_regions=regions, report26=REPORT_2026,
                           charts26=CHARTS_2026, bokeh_cdn=CDN.render(), chart_script=script,
                           scatter_div=scatter_div, bars_div=bars_div, scatter_id=scatter.id)


@app.route("/universities-2026")
def universities_2026():
    rows = university_lists_2026()
    subject = request.args.get("subject", 1, type=int)
    if not 1 <= subject <= len(rows):
        return redirect(url_for("universities_2026"))
    return render_template("universities_2026.html", rows=rows, subject=subject,
                           row=rows[subject - 1], report26=REPORT_2026, charts26=CHARTS_2026)


@app.route("/methodology")
def methodology():
    return render_template(
        "methodology.html",
        report_2021=TUBITAK_2021_REPORT,
        report_2023=TUBITAK_2023_REPORT,
        tubitak_method=TUBITAK_METHOD,
    )


def year_charts_context(years):
    """What year_charts.html needs: Home shows 2026 only, Services all years."""
    text = {**EXPLORE_TEXT[session.get("lang", "en")], **SERVICES_TEXT[session.get("lang", "en")]}
    averages = {year: (frame["kp"].mean(), frame["hp"].mean())
                for year, frame in ((2021, DF21[DF21["alt_alan"].notna()]), (2023, DF23[DF23["alt_alan"].notna()]))}
    rows = field_results(2026)
    averages[2026] = tuple(sum(r[key] for r in rows) / len(rows) for key in ("quality", "volume"))
    script, charts = services_charts(averages, text, years)
    # ana1, ana2 and ana26 are the parameters of older links, from when each year had its own menu.
    requested = next((request.args[key] for key in ("field", "ana1", "ana2", "ana26") if request.args.get(key)), "").strip()
    data = explore_data()
    # figure pages by the label used in the 2023 workbook
    reports = {str(index): REPORT_PAGES_2023[sub["label"]] for index, sub in enumerate(data["subs"])
               if 2023 in sub["years"] and sub["label"] in REPORT_PAGES_2023}
    return dict(x=text, data=data, charts=charts, chart_script=script, bokeh_cdn=CDN.render(),
                           page=dict(years=years, averages=averages, field=FIELDS_2026.get(requested, requested), reports=reports,
                                     footnotes=REPORT_FIELDS_WITHOUT_FIGURE, report23=TUBITAK_2023_REPORT),
                           report21=TUBITAK_2021_REPORT, report23=TUBITAK_2023_REPORT,
                           report26=REPORT_2026, charts26=CHARTS_2026)


@app.route("/services", methods=["GET"])
def services():
    return render_template("index.html", **year_charts_context([2021, 2023, 2026]))


@app.route("/analytics")
def analytics():
    """Display visitor analytics dashboard."""
    try:
        data = get_analytics_data()
    except sqlite3.Error:
        app.logger.exception("Could not load analytics")
        message = (
            "Analitik geçici olarak kullanılamıyor."
            if session.get("lang") == "tr"
            else "Analytics is temporarily unavailable."
        )
        return message, 503
    return render_template("analytics.html", data=data)

if __name__ == "__main__":
    app.run(debug=False, host="127.0.0.1", port=8100)
