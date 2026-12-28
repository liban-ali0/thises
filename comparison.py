from urllib.parse import urlencode

from bokeh.embed import components
from bokeh.models import ColumnDataSource, HoverTool
from bokeh.plotting import figure
from bokeh.resources import CDN

from theme import THEME


TEXT = {
    "en": {
        "nav": "Data and change", "title": "Coverage and 2021–2026 change",
        "intro": "128 subfields match within the same main field after explicit alias normalization. Labels in both workbooks remain visible for review.",
        "limits": "The arrows compare workbook scores. Matching labels alone does not establish identical institutional coverage or statistical significance.",
        "field": "Main field", "all": "All fields", "apply": "Apply",
        "chart": "Change in quality and volume", "quality": "Quality", "volume": "Volume",
        "legend": "Circles show 2021 workbook scores, triangles show 2023 workbook scores, and diamonds show 2026 university medians. Hover over a point to see the available scores for that subfield.",
        "coverage": "Data coverage", "name": "Subfield", "match": "Year matching",
        "matched": "Matched", "only21": "2021 score only", "only23": "2023 score only",
        "list": "Verified university list", "graph": "Official chart link",
        "footnote": "No 2023 chart; report footnote", "source": "2023 source",
        "q21": "Quality 2021", "v21": "Volume 2021", "q23": "Quality 2023",
        "v23": "Volume 2023", "dq": "ΔQuality", "dv": "ΔVolume",
        "labels": "Workbook labels, 2021 → 2023",
        "count": "{total} subfields · {matched} matched · {lists} verified university lists",
        "search": "Search subfields", "empty": "No matched subfields in this selection.",
        "note": "Source links identify report pages. Verified lists were checked visually against the report. Score-only rows retain their source workbook values.",
    },
    "tr": {
        "nav": "Veri ve değişim", "title": "Veri kapsamı ve 2021–2026 değişimi",
        "intro": "Çalışma dosyalarındaki 128 alt alan, aynı ana alan içinde eşleştirildi. Tabloda iki dosyadaki alt alan adlarını birlikte görebilirsiniz.",
        "limits": "Oklar, çalışma dosyalarındaki puanların yıllara göre değişimini gösterir. Alan adlarının eşleşmesi, iki yılda aynı kurumların kapsandığını veya puan farkının istatistiksel olarak anlamlı olduğunu göstermez.",
        "field": "Ana alan", "all": "Tüm alanlar", "apply": "Uygula",
        "chart": "Kalite ve hacimde değişim", "quality": "Kalite", "volume": "Hacim",
        "legend": "Daireler 2021, üçgenler 2023 çalışma dosyası puanlarını gösterir. Baklavalar 2026 üniversite ortancalarını gösterir. Alt alanın mevcut puanlarını görmek için noktanın üzerine gelin.",
        "coverage": "Veri kapsamı", "name": "Alt alan", "match": "Yıl eşleşmesi",
        "matched": "Eşleşti", "only21": "Yalnız 2021 puanı", "only23": "Yalnız 2023 puanı",
        "list": "Doğrulanmış üniversite listesi", "graph": "Resmî grafik bağlantısı",
        "footnote": "2023 raporundaki dipnot", "source": "2023 kaynağı",
        "q21": "Kalite 2021", "v21": "Hacim 2021", "q23": "Kalite 2023",
        "v23": "Hacim 2023", "dq": "ΔKalite", "dv": "ΔHacim",
        "labels": "Çalışma dosyalarındaki adlar, 2021 → 2023",
        "count": "{total} alt alan · {matched} eşleşme · {lists} doğrulanmış üniversite listesi",
        "search": "Alt alan ara", "empty": "Bu seçimde eşleşmiş alt alan yok.",
        "note": "Bağlantılar, TÜBİTAK raporundaki ilgili sayfalara yönlendirir. Portalda yayımlanan üniversite listeleri rapordaki grafiklerden doğrulanmıştır. Tabloda yalnızca bir yıla ait veri varsa o yılın puanı gösterilir.",
    },
}


def build_rows(data21, data23, aliases, pages, universities, footnotes, report):
    def indexed(frame):
        result = {}
        for row in frame.dropna(subset=["alan", "alt_alan"]).itertuples():
            canonical = aliases.get(row.alt_alan, row.alt_alan).casefold()
            key = (row.alan, canonical)
            if key in result:
                raise ValueError("Ambiguous year matching")
            result[key] = row
        return result

    old, new = indexed(data21), indexed(data23)
    rows = []
    for key in sorted(old.keys() | new.keys()):
        a, b = old.get(key), new.get(key)
        reference = b if b is not None else a
        page = pages.get(b.alt_alan) if b is not None else footnotes[a.alan][1]
        status = "list" if b is not None and b.alt_alan in universities else "graph" if b is not None else "footnote"
        rows.append(dict(
            field=reference.alan, label=reference.alt_alan,
            label21=a.alt_alan if a is not None else "—",
            label23=b.alt_alan if b is not None else "—",
            match="matched" if a is not None and b is not None else "only21" if a is not None else "only23",
            q21=float(a.kp) if a is not None else None,
            v21=float(a.hp) if a is not None else None,
            q23=float(b.kp) if b is not None else None,
            v23=float(b.hp) if b is not None else None,
            dq=float(b.kp-a.kp) if a is not None and b is not None else None,
            dv=float(b.hp-a.hp) if a is not None and b is not None else None,
            status=status, source=f"{report}#page={page}", page=page,
        ))
    return rows


REPORT_2026 = "https://tubitak.gov.tr/sites/default/files/2026-11/2026-Yetkinlik-Rapor-NIHAI_V8.pdf"
CHARTS_2026 = "https://tubitak.gov.tr/tr/kurumsal/politikalar/universitelerin-alan-bazli-yetkinlik-analizi"

FIELDS_2026 = {"Gıda, Tarım ve Hayvancılık": "Gıda", "Malzeme Bilimleri": "Malzeme"}
LABELS_2026 = {
    "Büyük Veri ve Veri Analitiği": "Büyük Veri",
    "Robotik ve Mekatronik": "Robotik",
    "Siber Güvenlik": "Bilgi Güvenliği",
    "Yapay Zeka ve Makina Öğrenmesi": "Yapay Zeka",
    "Meteoroloji ve Atmosfer Bilimleri": "Meteoroloji",
    "Kitle İletişimi ve Araçları": "Kitle İletişimi",
    "Ulaştırma ve Lojistik (Hava Ulaşımı dahil)": "Ulaştırma ve Lojistik",
    "Kentleşme, Şehir ve Bölge Planlama": "Kentleşme",
}


def compare_2026(official_rows, historical_rows, aliases, selected):
    history = {(r["field"], aliases.get(r["label"], r["label"]).casefold()): r
               for r in historical_rows}
    result = []
    for row in official_rows:
        field = FIELDS_2026.get(row["field"], row["field"])
        if selected and field != selected:
            continue
        label = LABELS_2026.get(row["label"], row["label"])
        previous = history.get((field, aliases.get(label, label).casefold()))
        result.append(dict(row, previous=previous))
    return result


def change_chart(rows, comparison26, text):
    from bokeh.models import Arrow, OpenHead

    pairs = [row for row in rows if row["match"] == "matched"]
    if not pairs:
        return "", ""
    latest = {row["previous"]["label"]: row for row in comparison26
              if row["previous"] and row["previous"]["match"] == "matched"}
    data = []
    for row in pairs:
        current = latest.get(row["label"])
        data.append(dict(row,
                         q26=current["quality"] if current else float("nan"),
                         v26=current["volume"] if current else float("nan")))
    keys = ("label", "q21", "v21", "q23", "v23", "q26", "v26")
    source = ColumnDataSource({key: [row[key] for row in data] for key in keys})

    def limits(columns, highest):
        """Fit the axis to the points, with some space around them."""
        values = [row[key] for row in data for key in columns if row[key] == row[key]]
        return max(0, min(values) - 1.5), min(highest, max(values) + 1.5)

    plot = figure(height=500, sizing_mode="stretch_width", x_range=limits(("q21", "q23", "q26"), 61), y_range=limits(("v21", "v23", "v26"), 41),
                  title=text["chart"], tools="pan,wheel_zoom,box_zoom,reset,save", active_drag=None, active_scroll=None)
    plot.xaxis.axis_label = text["quality"]
    plot.yaxis.axis_label = text["volume"]
    for start, end, color, dash in [('21', '23', '#64748b', 'solid'),
                                    ('23', '26', '#06735b', 'dashed')]:
        plot.segment(f"q{start}", f"v{start}", f"q{end}", f"v{end}",
                     source=source, color=color, alpha=.65, line_dash=dash)
        plot.add_layout(Arrow(source=source, x_start=f"q{start}", y_start=f"v{start}",
                              x_end=f"q{end}", y_end=f"v{end}",
                              end=OpenHead(size=7, line_color=color), line_alpha=0))
    points = [
        plot.scatter(f"q{year[-2:]}", f"v{year[-2:]}", source=source,
                     marker=marker, size=size, color=color, legend_label=year, name=f"year-{year}")
        for year, marker, size, color in [
            ("2021", "circle", 8, "#00548a"),
            ("2023", "triangle", 10, "#c65b00"),
            ("2026", "diamond", 12, "#06735b"),
        ]
    ]
    plot.add_tools(HoverTool(renderers=points, tooltips=[
        (text["name"], "@label"),
        ("2021", "@q21{0.00} / @v21{0.00}"),
        ("2023", "@q23{0.00} / @v23{0.00}"),
        ("2026", "@q26{0.00} / @v26{0.00}"),
    ]))
    legend = plot.legend[0]
    plot.center.remove(legend)
    legend.orientation, legend.location = "horizontal", "center"
    plot.add_layout(legend, "below")
    return components(plot, theme=THEME)
