"""Shared look of the Bokeh charts, matching the site's font and ink colours."""
from bokeh.themes import Theme

FONT = "Figtree, Arial, sans-serif"
THEME = Theme(json={"attrs": {
    "Toolbar": {"logo": None},
    "Plot": {"outline_line_color": None},
    "Title": {"text_font": FONT, "text_color": "#12293b"},
    "Axis": {"axis_label_text_font": FONT, "axis_label_text_font_style": "normal", "axis_label_text_color": "#3d4f5e",
             "major_label_text_font": FONT, "major_label_text_color": "#3d4f5e", "axis_line_color": "#b4c1cb",
             "major_tick_line_color": "#b4c1cb", "minor_tick_line_color": None},
    "Grid": {"grid_line_color": "#dfe6eb"},
    "Legend": {"label_text_font": FONT, "label_text_color": "#12293b", "border_line_color": None},
}})
