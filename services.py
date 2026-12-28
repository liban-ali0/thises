"""Texts and charts for /services: one chart per year for the same main field and subfield."""
import math

from bokeh.embed import components
from bokeh.models import ColumnDataSource, CustomJS, HoverTool, Legend, LegendItem, Span
from bokeh.plotting import figure

from explore import YEARS
from theme import THEME

# The year drawn faintly behind each chart, for orientation.
OTHER_YEAR = {2021: 2023, 2023: 2021, 2026: 2023}
REFERENCE = (60 * .32, 40 * .32)

SERVICES_TEXT = {
    "en": {
        "all_years": "Follow this field through 2021, 2023 and 2026", "h1": "Research fields by year",
        "lead": "Choose a main field, then a subfield, to follow it through 2021, 2023 and 2026.",
        "years_shown": "Years shown", "last_year": "At least one year stays visible.",
        "choose_sub": "Choose a subfield", "guides": "Show guide lines",
        "legacy": "“{f}” was not found, so another field is shown.",
        "across": "{s} across the years", "across_start": "Choose a subfield above, or click a point or a table row, to see all three years together.",
        "year": "Year", "measure": "What the number is",
        "m2021": "Workbook score", "m2023": "Workbook score", "m2026": "Median of {n} universities",
        "change": "From 2021 to 2023, quality changed by {q} and volume by {v}.",
        "caution": "2021 and 2023 are workbook scores; 2026 is a median across universities. Do not read the difference as growth or decline.",
        "missing": "No figure under this name", "renamed": "Some subfields have different names in 2026, so a missing year does not mean the research stopped.",
        "h2021": "2021", "h2023": "2023", "h2026": "2026",
        "point2021": "Each point is a subfield’s score in the 2021 workbook.",
        "point2023": "Each point is a subfield’s score in the 2023 workbook.",
        "point2026": "Each point is the median of all universities in a subfield.",
        "behind": "Faint points show {y} for orientation.",
        "no_field": "{f} has no {y} data. Choose another main field or another year.",
        "chart_label": "Scatter chart of quality and volume for {f}, {y}. The table below has the same values.",
        "panel_start": "Choose a subfield to see its universities.",
        "not_in_year": "{s} has no {y} figure under this name.",
        "listed_count": "{x} of {n} universities listed ({p})",
        "no_band": "No universities in this band",
        "codes": "2021 worksheet code", "codes_hint": "The first three numbers count the universities in each band: 90–100, 75–90 and 50–75.", "index": "Worksheet index",
        "above_count": "{x} of {n} universities are above both medians",
        "above_2023": "{x} universities are above both medians",
        "medians": "Quality median {q} / 60 · Volume median {v} / 40",
        "total_note": "Sorted by total. The portal calculates the total and place from quality + volume.",
        "total": "Total",
        "ostim_place": "OSTİM Teknik Üniversitesi: place {p}",
        "ostim_listed": "OSTİM Teknik Üniversitesi is on this list.",
        "ostim_absent": "OSTİM Teknik Üniversitesi is not on this list.",
        "ostim_unscored": "OSTİM Teknik Üniversitesi has no score in this subfield.",
        "ostim_more": "OSTİM in 2026",
        "no": "No.", "sub": "Subfield", "table_label": "Subfields in {f}, {y}",
        "download": "Download table (CSV)",
        "legend_year": "{y} subfields", "legend_mean": "Average of this field", "legend_all": "Average of all fields",
        "legend_ref": "32% reference", "legend_diag": "Main diagonal", "legend_line": "Line through the average of all fields",
        "legend_band": "Band around the diagonal", "legend_refband": "Band from the 32% reference", "legend_arc": "Arcs of equal MP",
        "data_title": "Data and reports", "excel": "Data (Excel)", "pdf": "TÜBİTAK report (PDF)", "online": "TÜBİTAK website",
        "field_names": "Field and subfield names follow TÜBİTAK’s Turkish originals.",
    },
    "tr": {
        "all_years": "Bu alanı 2021, 2023 ve 2026 boyunca izleyin", "h1": "Yıllara göre araştırma alanları",
        "lead": "Bir ana alan ve alt alan seçerek 2021, 2023 ve 2026 verilerini birlikte izleyin.",
        "years_shown": "Gösterilen yıllar", "last_year": "En az bir yıl açık kalmalıdır.",
        "choose_sub": "Alt alan seçin", "guides": "Kılavuz çizgilerini göster",
        "legacy": "“{f}” bulunamadığı için başka bir alan gösteriliyor.",
        "across": "Yıllara göre {s}", "across_start": "Üç yılı birlikte görmek için yukarıdan bir alt alan seçin ya da bir noktaya veya tablo satırına tıklayın.",
        "year": "Yıl", "measure": "Sayının anlamı",
        "m2021": "Çalışma dosyası puanı", "m2023": "Çalışma dosyası puanı", "m2026": "{n} üniversitenin ortancası",
        "change": "2021’den 2023’e kalite {q}, hacim {v} değişti.",
        "caution": "2021 ve 2023 çalışma dosyası puanı, 2026 ise üniversitelerin ortancasıdır. Aradaki farkı artış veya düşüş olarak yorumlamayın.",
        "missing": "Bu adla veri yok", "renamed": "Bazı alt alanların adı 2026’da farklıdır. Bir yılın eksik olması araştırmanın durduğu anlamına gelmez.",
        "h2021": "2021", "h2023": "2023", "h2026": "2026",
        "point2021": "Her nokta, bir alt alanın 2021 çalışma dosyasındaki puanıdır.",
        "point2023": "Her nokta, bir alt alanın 2023 çalışma dosyasındaki puanıdır.",
        "point2026": "Her nokta, bir alt alandaki tüm üniversitelerin ortancasıdır.",
        "behind": "Soluk noktalar, karşılaştırma için {y} verisini gösterir.",
        "no_field": "{f} için {y} verisi yok. Başka bir ana alan veya yıl seçin.",
        "chart_label": "{f}, {y}: kalite ve hacim dağılım grafiği. Aynı değerler aşağıdaki tabloda yer alır.",
        "panel_start": "Üniversiteleri görmek için bir alt alan seçin.",
        "not_in_year": "{s} için {y} yılında bu adla veri yok.",
        "listed_count": "{n} üniversiteden {x} tanesi listede ({p})",
        "no_band": "Bu bantta üniversite yok",
        "codes": "2021 çalışma sayfası kodu", "codes_hint": "İlk üç sayı, her banttaki üniversite sayısını gösterir: 90–100, 75–90 ve 50–75.", "index": "Çalışma sayfası indeksi",
        "above_count": "{n} üniversiteden {x} tanesi her iki ortancanın üzerinde",
        "above_2023": "{x} üniversite her iki ortancanın üzerinde",
        "medians": "Kalite ortancası {q} / 60 · Hacim ortancası {v} / 40",
        "total_note": "Toplama göre sıralanmıştır. Toplam ve sıra, portal tarafından kalite + hacim olarak hesaplanır.",
        "total": "Toplam",
        "ostim_place": "OSTİM Teknik Üniversitesi: sıra {p}",
        "ostim_listed": "OSTİM Teknik Üniversitesi bu listede.",
        "ostim_absent": "OSTİM Teknik Üniversitesi bu listede değil.",
        "ostim_unscored": "OSTİM Teknik Üniversitesinin bu alt alanda puanı yok.",
        "ostim_more": "2026’da OSTİM",
        "no": "No.", "sub": "Alt alan", "table_label": "{f} alt alanları, {y}",
        "download": "Tabloyu indir (CSV)",
        "legend_year": "{y} alt alanları", "legend_mean": "Bu alanın ortalaması", "legend_all": "Tüm alanların ortalaması",
        "legend_ref": "%32 referansı", "legend_diag": "Ana köşegen", "legend_line": "Tüm alanların ortalamasından geçen çizgi",
        "legend_band": "Köşegen çevresindeki bant", "legend_refband": "%32 referansından çıkan bant", "legend_arc": "Eşit MP yayları",
        "data_title": "Veriler ve raporlar", "excel": "Veri (Excel)", "pdf": "TÜBİTAK raporu (PDF)", "online": "TÜBİTAK sitesi",
        "field_names": "Alan ve alt alan adları TÜBİTAK’ın kullandığı adlardır.",
    },
}


def year_chart(year, average, text):
    """One year's chart. services.js fills the sources, zoom and selection by model name."""
    plot = figure(name=f"plot-{year}", height=520, sizing_mode="stretch_width", x_range=(0, 60), y_range=(0, 40),
                  tools="pan,wheel_zoom,box_zoom,reset,save", active_drag=None, active_scroll=None, title=str(year))
    plot.title.text_font_size = "12pt"
    plot.toolbar.logo = None
    plot.xaxis.axis_label, plot.yaxis.axis_label = text["quality"], text["volume"]
    plot.grid.grid_line_alpha = .35
    items = {}

    # Guides start hidden, except the 32% reference.
    def guide(label, points, **style):
        lines = [plot.line(*zip(*line), visible=False, line_dash="dashed", name="guide", **style) for line in points]
        items[label] = (lines, False)

    def arc(radius):
        angles = [math.pi / 2 * step / 90 for step in range(91)]
        return [(radius * math.cos(a), radius * math.sin(a)) for a in angles]

    guide("legend_diag", [[(0, 0), (60, 40)]], line_color="#6b7280", line_width=1.5)
    guide("legend_line", [[(0, 0), (60, 60 * average[1] / average[0])]], line_color="#374151", line_width=1.5)
    if year != 2026:
        guide("legend_band", [[(0, 0), (54, 40)], [(0, 0), (60, 36)]], line_color="#a16207")
        guide("legend_refband", [[REFERENCE, (54, 40)], [REFERENCE, (60, 36)]], line_color="#7e22ce")
        radii = [math.hypot(*p) for p in (REFERENCE, (30, 20), (47.5, 22.5), (54, 36))]
        guide("legend_arc", [arc(r) for r in radii], line_color="#8b6f5c")
    for value, dimension in zip(REFERENCE, ("height", "width")):
        plot.add_layout(Span(location=value, dimension=dimension, line_color="#b53a30", line_dash="dashed", line_alpha=.6))
    reference = plot.scatter([REFERENCE[0]], [REFERENCE[1]], marker="x", size=10, line_width=2, color="#b53a30")

    mean = plot.scatter("x", "y", source=ColumnDataSource(name=f"mean-{year}", data=dict(x=[], y=[])),
                        marker="square", size=11, fill_color="#ffffff", line_color="#374151", line_width=2,
                        visible=False, name="guide")
    overall = plot.scatter([average[0]], [average[1]], marker="inverted_triangle", size=12, fill_color="#ffffff",
                           line_color="#374151", line_width=2, visible=False, name="guide")

    def dots(name, shown_year, **style):
        marker, color = YEARS[shown_year]
        source = ColumnDataSource(name=name, data={key: [] for key in ("x", "y", "label", "mp", "size", "alpha", "line", "id")})
        return plot.scatter("x", "y", source=source, marker=marker, size="size", line_color="line", line_width=1.5,
                            fill_color=color, fill_alpha="alpha", line_alpha="alpha", **style)

    other_year = OTHER_YEAR[year]
    other = dots(f"other-{year}", other_year)
    main = dots(f"points-{year}", year)
    entries = [("legend_year", [main], year, True), ("legend_year", [other], other_year, True),
               ("legend_ref", [reference], None, True), ("legend_mean", [mean], None, False),
               ("legend_all", [overall], None, False),
               *[(label, lines, None, False) for label, (lines, _) in items.items()]]
    plot.add_layout(Legend(name=f"legend-{year}", orientation="horizontal", location="center", ncols=3,
                           click_policy="hide", label_text_font_size="12px", items=[
        LegendItem(name="item" if always else "guide-item", visible=always, renderers=renderers,
                   label=text[key].format(y=shown_year)) for key, renderers, shown_year, always in entries]), "below")

    for renderer, shown_year in ((main, year), (other, other_year)):
        plot.add_tools(HoverTool(renderers=[renderer], limit=3, description=str(shown_year), tooltips=[
            (str(shown_year), "@label"), (text["quality"], "@x{0.00}"), (text["volume"], "@y{0.00}"), ("MP", "@mp{0.00}")]))
    plot.toolbar.tools[-1].visible = False
    plot.toolbar.tools[-2].visible = False
    # The nearest point is chosen from the exact position, because points often overlap.
    plot.js_on_event("tap", CustomJS(args=dict(plot=plot, year=year),
                                     code="window.servicesTap(year, plot, cb_obj.x, cb_obj.y);"))
    return plot


def services_charts(averages, text, years):
    return components({str(year): year_chart(year, averages[year], text) for year in years}, theme=THEME)
