"""Data, texts and charts for /explore and /rankings."""
import re

from bokeh.embed import components
from bokeh.models import (ColumnDataSource, CustomJS, HoverTool, LabelSet, Legend, LegendItem,
                          Span, TapTool)
from bokeh.plotting import figure

from theme import THEME

from comparison import FIELDS_2026, compare_2026

# Same colours and markers as the change chart in comparison.py.
YEARS = {2021: ("circle", "#00548a"), 2023: ("triangle", "#c65b00"), 2026: ("diamond", "#06735b")}

TEXT = {
    "en": {
        "compare_link": "Compare with another university",
        "nav": "Explore", "title": "Explore the graph",
        "intro": "Pick one or more years, then click a point or choose a university to see its places.",
        "view": "Graph", "view_sub": "Subfields", "view_uni": "Universities",
        "scale": "Zoom", "scale_fit": "Fit to points", "scale_full": "Full scale",
        "years": "Data year", "years_hint": "Select one or several",
        "field": "Main field", "all": "All fields", "subfield": "Subfield",
        "any_subfield": "All subfields", "university": "University",
        "uni_placeholder": "Type a name…", "clear": "Clear selection",
        "quality": "Quality P", "volume": "Volume P", "place": "Place", "score": "Total",
        "band": "Band", "of": "{p} of {n}", "listed": "Listed", "not_listed": "–",
        "sub_title": "Quality and volume by subfield", "uni_title": "Universities in {s} (2026)",
        "uni_only": "Only 2026 has quality and volume scores for each university, so this graph always shows 2026.",
        "reference": "Dashed lines mark the 32% reference (19.2 quality, 12.8 volume).",
        "medians": "Dashed lines mark the medians of this subfield.",
        "start": "Click a point on the graph, or choose a subfield or university above.",
        "open_uni": "Show these universities on the graph", "open_sub": "Back to the subfield graph",
        "summary21": "2021: listed in {n} subfields, 1st in {f}",
        "summary23": "2023: listed in {n} subfields",
        "summary26": "2026: scored in {n} subfields, 1st in {f}",
        "none": "No data for the selected years.", "unknown": "No university with this name.",
        "no_list": "No university list for this year.",
        "note21": "Places come from the 2021 ranking workbook, which lists only the 50–100 bands.",
        "note23": "The 2023 report lists universities above both medians without numbered places.",
        "note26": "Places are calculated from the 2026 total score (quality + volume). Ties share a place.",
        "compare": "2021 and 2026 places use different methods, so a change in place is not a like-for-like comparison.",
    },
    "tr": {
        "compare_link": "Başka bir üniversiteyle karşılaştır",
        "nav": "Keşfet", "title": "Grafiği keşfet",
        "intro": "Bir veya birden fazla yıl seçin. Sıralamaları görmek için bir noktaya tıklayın veya üniversite seçin.",
        "view": "Grafik", "view_sub": "Alt alanlar", "view_uni": "Üniversiteler",
        "scale": "Yakınlaştırma", "scale_fit": "Noktalara sığdır", "scale_full": "Tam ölçek",
        "years": "Veri yılı", "years_hint": "Bir veya birkaç yıl seçin",
        "field": "Ana alan", "all": "Tüm alanlar", "subfield": "Alt alan",
        "any_subfield": "Tüm alt alanlar", "university": "Üniversite",
        "uni_placeholder": "Ad yazın…", "clear": "Seçimi temizle",
        "quality": "Kalite P", "volume": "Hacim P", "place": "Sıra", "score": "Toplam",
        "band": "Bant", "of": "{p} / {n}", "listed": "Listede", "not_listed": "–",
        "sub_title": "Alt alanlara göre kalite ve hacim", "uni_title": "{s} alanındaki üniversiteler (2026)",
        "uni_only": "Üniversite bazında kalite ve hacim puanı yalnız 2026 için bulunduğundan bu grafik her zaman 2026 verisini gösterir.",
        "reference": "Kesikli çizgiler %32 referansını gösterir (kalite 19,2, hacim 12,8).",
        "medians": "Kesikli çizgiler bu alt alanın ortancalarını gösterir.",
        "start": "Grafikte bir noktaya tıklayın veya yukarıdan alt alan ya da üniversite seçin.",
        "open_uni": "Bu üniversiteleri grafikte göster", "open_sub": "Alt alan grafiğine dön",
        "summary21": "2021: {n} alt alanda listede, {f} alt alanda birinci",
        "summary23": "2023: {n} alt alanda listede",
        "summary26": "2026: {n} alt alanda puanı var, {f} alt alanda birinci",
        "none": "Seçilen yıllar için veri yok.", "unknown": "Bu adla bir üniversite bulunamadı.",
        "no_list": "Bu yıl için üniversite listesi yok.",
        "note21": "Sıralar, yalnız 50–100 bantlarını listeleyen 2021 sıralama dosyasından alınmıştır.",
        "note23": "2023 raporu, her iki ortancanın üzerindeki üniversiteleri numaralı sıra vermeden listeler.",
        "note26": "Sıralar 2026 toplam puanına (kalite + hacim) göre hesaplanmıştır. Eşit puanlar aynı sırayı alır.",
        "compare": "2021 ve 2026 sıraları farklı yöntemlere dayandığından sıra değişimi birebir karşılaştırma değildir.",
    },
}

RANKINGS_TEXT = {
    "en": {
        "nav": "Rankings", "title": "Rankings",
        "tab_leaders": "Leaderboard", "tab_compare": "Compare universities", "tab_table": "2021 ranking table",
        "year": "Data year", "metric": "Count", "m_listed": "Subfields listed", "m_first": "1st places",
        "m_top3": "Top 3 places", "rank": "Rank", "show_all": "Show all {n} universities", "show_top": "Show the top 20",
        "about_listed2021": "Number of subfields where the university is in the 50–100 bands of the 2021 ranking workbook.",
        "about_listed2023": "Number of subfields where the 2023 report lists the university above both medians. It gives no numbered places.",
        "about_listed2026": "Number of subfields where the university is above both the quality and volume medians in 2026.",
        "about_first": "Number of subfields where the university is 1st.",
        "about_top3": "Number of subfields where the university is 1st, 2nd or 3rd.",
        "ostim_none": "OSTİM Teknik Üniversitesi has none in this selection.",
        "bands": "Band", "uni_a": "First university", "uni_b": "Second university", "years": "Data years",
        "years_hint": "Select one or several", "only_both": "Only subfields where both appear",
        "pick_two": "Choose two universities to compare their places.",
        "same": "Choose two different universities.",
        "verdict": "{y}: both have a place in {n} subfields. {a} is ahead in {x}, {b} in {z}, tied in {t}.",
        "verdict23": "2023: both are listed in {n} subfields. The report gives no places.",
        "bold": "Bold marks the better place. A dash means the university is not in that year's data for the subfield.",
        "no_rows": "Nothing matches this selection.",
        "search": "Search", "search_hint": "Subfield or university", "no": "No.", "listed_of": "Listed", "share": "%",
        "band90": "90–100 band", "band75": "75–90 band", "band50": "50–75 band",
        "table_about": "All rows of the 2021 ranking workbook. The number before each university is its place in the subfield. Click a column title to sort, or a university to open its profile.",
        "count": "{n} of {total} rows",
    },
    "tr": {
        "nav": "Sıralamalar", "title": "Sıralamalar",
        "tab_leaders": "Genel sıralama", "tab_compare": "Üniversite karşılaştırma", "tab_table": "2021 sıralama tablosu",
        "year": "Veri yılı", "metric": "Ölçüt", "m_listed": "Listelenen alt alanlar", "m_first": "Birincilikler",
        "m_top3": "İlk üç sıra", "rank": "Sıra", "show_all": "{n} üniversitenin tümünü göster", "show_top": "İlk 20’yi göster",
        "about_listed2021": "Üniversitenin 2021 sıralama dosyasında 50–100 bantlarında yer aldığı alt alan sayısı.",
        "about_listed2023": "2023 raporunda üniversitenin her iki ortancanın üzerinde listelendiği alt alan sayısı. Raporda numaralı sıra yoktur.",
        "about_listed2026": "Üniversitenin 2026’da hem kalite hem hacim ortancasının üzerinde olduğu alt alan sayısı.",
        "about_first": "Üniversitenin birinci olduğu alt alan sayısı.",
        "about_top3": "Üniversitenin ilk üçte yer aldığı alt alan sayısı.",
        "ostim_none": "OSTİM Teknik Üniversitesi bu seçimde yer almıyor.",
        "bands": "Bant", "uni_a": "Birinci üniversite", "uni_b": "İkinci üniversite", "years": "Veri yılları",
        "years_hint": "Bir veya birkaç yıl seçin", "only_both": "Yalnız ikisinin de yer aldığı alt alanlar",
        "pick_two": "Sıralarını karşılaştırmak için iki üniversite seçin.",
        "same": "İki farklı üniversite seçin.",
        "verdict": "{y}: {n} alt alanda ikisinin de sırası var. Önde olunan alt alan sayısı: {a} {x}, {b} {z}. Eşitlik: {t}.",
        "verdict23": "2023: {n} alt alanda ikisi de listede. Raporda sıra verilmemiştir.",
        "bold": "Kalın yazı daha iyi sırayı gösterir. Çizgi, üniversitenin o yılın verisinde bu alt alanda yer almadığını gösterir.",
        "no_rows": "Bu seçime uyan kayıt yok.",
        "search": "Ara", "search_hint": "Alt alan veya üniversite", "no": "No.", "listed_of": "Listelenen", "share": "%",
        "band90": "90–100 bandı", "band75": "75–90 bandı", "band50": "50–75 bandı",
        "table_about": "2021 sıralama dosyasının tüm satırları. Üniversite adının önündeki sayı, alt alandaki sırasıdır. Sıralamak için sütun başlığına, profilini açmak için üniversiteye tıklayın.",
        "count": "{total} satırdan {n} tanesi",
    },
}

# Names that normalization alone does not join. Keys and values are normalized, without "üniversitesi".
UNIVERSITY_ALIASES = {
    # 2021 workbook
    "abant izzet baysal": "bolu abant izzet baysal", "acıbadem m. ali aydınlar": "acıbadem mehmet ali aydınlar",
    "armara": "marmara", "mehmet akif ersoy": "burdur mehmet akif ersoy",
    "tobb ekonomi ve tekn.": "tobb ekonomi ve teknoloji", "istanbul cerrahpaşa": "istanbul-cerrahpaşa",
    "istanbul yeni yüzyıl": "yeni yüzyıl", "izmir yüksek teknoloji ens.": "izmir yüksek teknoloji enstitüsü",
    # 2023 report, full names
    "bilkent": "ihsan doğramacı bilkent", "bezmialem vakıf": "bezm-i alem vakıf",
    "ömer halisdemir": "niğde ömer halisdemir", "nişantaşı": "istanbul nişantaşı",
    # 2023 report, chart abbreviations
    "100.yıl": "van yüzüncü yıl", "17eylül": "bandırma onyedi eylül", "18mart": "çanakkale onsekiz mart",
    "19mayıs": "ondokuz mayıs", "7aralık": "kilis 7 aralık", "9eylül": "dokuz eylül",
    "a.evran": "kırşehir ahi evran", "a.gül": "abdullah gül", "a.menderes": "aydın adnan menderes",
    "a.çoruh": "artvin çoruh", "alkü": "alanya alaaddin keykubat", "acıbadem": "acıbadem mehmet ali aydınlar",
    "ad.btü": "adana alparslan türkeş bilim ve teknoloji", "ankmedip": "ankara medipol", "arel": "istanbul arel",
    "ağ.i.çeçen": "ağrı ibrahim çeçen", "b.ecevit": "zonguldak bülent ecevit", "b.eren": "bitlis eren",
    "b.yıldırım": "erzincan binali yıldırım", "b.ş.edebali": "bilecik şeyh edebali", "b.şehir": "bahçeşehir",
    "beykent": "istanbul beykent", "bezmialem": "bezm-i alem vakıf", "bilgi": "istanbul bilgi",
    "bozok": "yozgat bozok", "bur.tek": "bursa teknik", "c.bayar": "manisa celal bayar",
    "cerrahpaşa": "istanbul-cerrahpaşa", "cumhuriyet": "sivas cumhuriyet", "d.pınar": "kütahya dumlupınar",
    "dem.bil": "demiroğlu bilim", "erz.tek": "erzurum teknik", "esenyurt": "istanbul esenyurt",
    "eskitek": "eskişehir teknik", "f.s.mehmet": "fatih sultan mehmet vakıf", "gopü": "tokat gaziosmanpaşa",
    "gebzetek": "gebze teknik", "gedik": "istanbul gedik", "gelişim": "istanbul gelişim",
    "h.kalyoncu": "hasan kalyoncu", "ıspubü": "ısparta uygulamalı bilimler", "k.has": "kadir has",
    "k.mehmetbey": "karamanoğlu mehmetbey", "k.çelebi": "izmir katip çelebi",
    "k.istiklal": "kahramanmaraş istiklal", "ktü": "karadeniz teknik", "karatay": "kto karatay",
    "karatekin": "çankırı karatekin", "kocatepe": "afyon kocatepe", "kon.gı.ta": "konya gıda ve tarım",
    "kon.tek": "konya teknik", "kütsbü": "kütahya sağlık bilimleri", "l.hekim": "lokman hekim",
    "m.alparslan": "muş alparslan", "m.kemal": "hatay mustafa kemal", "m.sinan": "mimar sinan güzel sanatlar",
    "m.t.özal": "malatya turgut özal", "maersoy": "burdur mehmet akif ersoy", "muğla": "muğla sıtkı koçman",
    "n.erbakan": "necmettin erbakan", "n.h.b.veli": "nevşehir hacı bektaş veli", "n.kemal": "tekirdağ namık kemal",
    "n.yazgan": "nuh naci yazgan", "odtü": "orta doğu teknik", "okan": "istanbul okan",
    "os.k.ata": "osmaniye korkut ata", "osmangazi": "eskişehir osmangazi", "p.reis": "piri reis",
    "r.t.erdoğan": "recep tayyip erdoğan", "s.demirel": "süleyman demirel",
    "s.zaim": "istanbul sabahattin zaim", "s.imam": "kahramanmaraş sütçü imam",
    "sakubü": "sakarya uygulamalı bilimler", "sağbilü": "sağlık bilimleri", "sivbtü": "sivas bilim ve teknoloji",
    "thk": "türk hava kurumu", "tobb": "tobb ekonomi ve teknoloji", "uludağ": "bursa uludağ",
    "y.beyazıt": "ankara yıldırım beyazıt", "y.yüzyıl": "yeni yüzyıl", "y.ihtisas": "yüksek ihtisas",
    "yıldız": "yıldız teknik", "ö.halisd.": "niğde ömer halisdemir", "i.baysal": "bolu abant izzet baysal",
    "iste": "iskenderun teknik", "itü": "istanbul teknik", "iyte": "izmir yüksek teknoloji enstitüsü",
    "ibnhaldun": "ibn haldun", "ist.aydın": "istanbul aydın", "ist.kültür": "istanbul kültür",
    "ist.meden": "istanbul medeniyet", "ist.medip": "istanbul medipol", "ist.rumeli": "istanbul rumeli",
    "ist.tic.": "istanbul ticaret", "iz.bakır": "izmir bakırçay", "iz.demok": "izmir demokrasi",
    "iz.ekon": "izmir ekonomi", "iz.tınaz": "izmir tınaztepe", "iü": "istanbul",
}
ACRONYMS = {"mef", "ted", "tobb", "kto"}
SPECIAL = {"ostim": "OSTİM", "sanko": "SANKO"}


def turkish_lower(text):
    return text.replace("I", "ı").replace("İ", "i").lower()


def university_key(name):
    text = turkish_lower(name).translate(str.maketrans("âî", "ai"))
    text = re.sub(r"\s*(üniversitesi|\bün\b\.?|\bü\.)", "", text)
    text = re.sub(r"\s+", " ", text).strip()
    return UNIVERSITY_ALIASES.get(text, text)


def display_name(key):
    def word(match):
        part = match.group()
        if part in SPECIAL:
            return SPECIAL[part]
        if part in ACRONYMS:
            return part.upper()
        if part in ("ve", "i"):
            return part
        return {"i": "İ", "ı": "I"}.get(part[0], part[0].upper()) + part[1:]

    name = re.sub(r"[^\W\d_]+", word, key)
    if name == "İstanbul-Cerrahpaşa":
        return "İstanbul Üniversitesi-Cerrahpaşa"
    return name if key.endswith("enstitüsü") else name + " Üniversitesi"


def build_data(history, rows_2026, scores_2026, rankings, ranking_label, lists_2023, aliases):
    """Join the three years on subfield and university.

    history is build_rows() output. ranking_label maps a 2021 label to its key in rankings.
    Returns subfields (year -> [quality, volume, university count]), university names, and one
    entry list per year: 2021 [sub, uni, place, band, code], 2023 [sub, uni],
    2026 [sub, uni, quality, volume, place, above both medians]. sheet holds the rows of the 2021
    ranking workbook: [number, label, sub or None, university count, listed count,
    ring counts].
    """
    subs, unis, uni_index = [], [], {}
    entries = {2021: [], 2023: [], 2026: []}

    def uni(name):
        key = university_key(name)
        if key not in uni_index:
            uni_index[key] = len(unis)
            unis.append(display_name(key))
        return uni_index[key]

    position, sheet_sub = {}, {}
    for row in history:
        index = position[row["field"], row["label"]] = len(subs)
        years = {}
        if row["q21"] is not None:
            key = ranking_label(row["label21"])
            ranking = rankings.get(key)
            sheet_sub[key] = index
            years[2021] = [row["q21"], row["v21"], ranking["total_count"] if ranking else None]
            for band, group in (ranking["bands"] if ranking else {}).items():
                for item in group["universities"]:
                    # The first number of a code such as X-2-1-1-1 is the overall place.
                    place = int(re.search(r"\d+", item["code"]).group())
                    entries[2021].append([index, uni(item["name"]), place, band, item["code"]])
        if row["q23"] is not None:
            years[2023] = [row["q23"], row["v23"], None]
            listed = {uni(name) for name in lists_2023.get(row["label23"], [])}
            entries[2023].extend([index, u] for u in sorted(listed))
        subs.append(dict(field=row["field"], label=row["label"], years=years))

    scores = {}
    for field, label, name, quality, volume in scores_2026:
        scores.setdefault((field, label), []).append((name, quality, volume))
    for row in compare_2026(rows_2026, history, aliases, ""):
        previous = row["previous"]
        if previous:
            index = position[previous["field"], previous["label"]]
        else:
            index = len(subs)
            subs.append(dict(field=FIELDS_2026.get(row["field"], row["field"]),
                             label=row["label"], years={}))
        subs[index]["years"][2026] = [row["quality"], row["volume"], row["n"]]
        group = scores.get((row["field"], row["label"]), [])
        totals = [q + v for _, q, v in group]
        for (name, quality, volume), total in zip(group, totals):
            place = 1 + sum(other > total for other in totals)
            entries[2026].append([index, uni(name), round(quality, 2), round(volume, 2), place,
                                  int(quality > row["quality"] and volume > row["volume"])])

    for sub in subs:
        sub["years"] = {y: [round(q, 4), round(v, 4), n] for y, (q, v, n) in sub["years"].items()}
    sheet = sorted([r["ranking"], label, sheet_sub.get(label), r["total_count"], r["local_count"], r["tuple"]]
                   for label, r in rankings.items())
    return dict(subs=subs, unis=unis, entries=entries, sheet=sheet)


def explore_charts(text):
    """Return Bokeh components for the two graphs. explore.js fills their data sources."""
    def base(name, **options):
        plot = figure(name=name, height=600, sizing_mode="stretch_width", x_range=(0, 62), y_range=(0, 42),
                      tools="pan,wheel_zoom,box_zoom,reset,save", active_scroll=None, active_drag=None, **options)
        plot.xaxis.axis_label, plot.yaxis.axis_label = text["quality"], text["volume"]
        plot.grid.grid_line_alpha = .35
        plot.title.text_font_size = "13pt"
        return plot

    def points(plot, name, marker, color, size):
        source = ColumnDataSource(name=f"src-{name}", data={key: [] for key in (
            "x", "y", "label", "info", "place", "id", "alpha", "size", "line")})
        dots = plot.scatter("x", "y", source=source, marker=marker, size="size", color=color,
                            fill_alpha="alpha", line_alpha="alpha", line_color="line", line_width=1.5,
                            nonselection_fill_alpha="alpha", nonselection_line_alpha="alpha")
        source.selected.js_on_change("indices", CustomJS(
            args=dict(source=source, name=name),
            code="if (cb_obj.indices.length) window.explorePick(name, source.data.id[cb_obj.indices[0]]);"))
        plot.add_layout(LabelSet(x="x", y="y", text="place", source=source, x_offset=7, y_offset=4,
                                 text_font_size="9pt", text_color="#1f2937"))
        return dots

    subs = base("plot-sub", title=text["sub_title"])
    link = ColumnDataSource(name="src-links", data=dict(xs=[], ys=[]))
    subs.multi_line("xs", "ys", source=link, color="#64748b", line_alpha=.45, line_width=1.5)
    renderers = [points(subs, str(year), marker, color, 9) for year, (marker, color) in YEARS.items()]
    subs.add_layout(Legend(orientation="horizontal", location="center", items=[
        LegendItem(name=f"legend-{year}", label=str(year), renderers=[dots])
        for year, dots in zip(YEARS, renderers)]), "below")
    for value, dimension in ((19.2, "height"), (12.8, "width")):
        subs.add_layout(Span(location=value, dimension=dimension, line_color="#b53a30",
                             line_dash="dashed", line_alpha=.5))

    unis = base("plot-uni", title="2026")  # An empty title would get no space in the layout.
    dots = points(unis, "uni", *YEARS[2026], 10)
    for name, dimension in (("median-q", "height"), ("median-v", "width")):
        unis.add_layout(Span(name=name, location=0, dimension=dimension, line_color="#64748b",
                             line_dash="dashed"))

    for plot, marks in ((subs, renderers), (unis, [dots])):
        tap = TapTool(renderers=marks)
        plot.add_tools(tap, HoverTool(renderers=marks, limit=3, tooltips=[
            ("", "@label"), ("", "@info"), (text["quality"], "@x{0.00}"), (text["volume"], "@y{0.00}")]))
        plot.toolbar.active_tap = tap
    return components((subs, unis), theme=THEME)
