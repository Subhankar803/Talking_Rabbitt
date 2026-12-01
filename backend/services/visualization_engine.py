"""
visualization_engine.py

Takes analytics results (plain dicts) and shapes them into chart specs
the frontend can hand straight to Chart.js. Returns a uniform structure:
{ "type": "line"|"bar"|"pie"|"scatter", "labels": [...], "datasets": [...] }
so charts.js on the frontend has one rendering path regardless of source.
"""
from __future__ import annotations


def trend_to_chart(trend: dict, label: str = None) -> dict:
    if "error" in trend:
        return {"error": trend["error"]}
    ds_label = label or trend["metric"]
    if not label and trend.get("filter_val"):
        ds_label = f"{trend['metric']} ({trend['filter_val']})"
    return {
        "type": "line",
        "labels": trend["periods"],
        "datasets": [{
            "label": ds_label,
            "data": trend["values"],
        }],
    }


import re

_COUNTRY_MAP = {
    "united states": ["US"], "united states of america": ["US"], "usa": ["US"], "u.s.a.": ["US"], "u.s.": ["US"], "us": ["US"],
    "india": ["IN"], "ind": ["IN"],
    "china": ["CN"], "chn": ["CN"], "prc": ["CN"],
    "united kingdom": ["GB"], "great britain": ["GB"], "uk": ["GB"], "u.k.": ["GB"], "england": ["GB"], "britain": ["GB"], "gb": ["GB"],
    "germany": ["DE"], "deu": ["DE"], "de": ["DE"],
    "france": ["FR"], "fra": ["FR"], "fr": ["FR"],
    "brazil": ["BR"], "brasil": ["BR"], "bra": ["BR"], "br": ["BR"],
    "australia": ["AU"], "aus": ["AU"], "au": ["AU"],
    "canada": ["CA"], "can": ["CA"], "ca": ["CA"],
    "russia": ["RU"], "russian federation": ["RU"], "rus": ["RU"], "ru": ["RU"],
    "japan": ["JP"], "jpn": ["JP"], "jp": ["JP"],
    "south africa": ["ZA"], "zaf": ["ZA"], "za": ["ZA"],
    "italy": ["IT"], "ita": ["IT"],
    "spain": ["ES"], "esp": ["ES"], "es": ["ES"],
    "mexico": ["MX"], "mex": ["MX"], "mx": ["MX"],
    "indonesia": ["ID"], "idn": ["ID"],
    "singapore": ["SG"], "sgp": ["SG"], "sg": ["SG"],
    "south korea": ["KR"], "korea": ["KR"], "republic of korea": ["KR"], "kr": ["KR"],
    "netherlands": ["NL"], "holland": ["NL"], "nld": ["NL"], "nl": ["NL"],
    "switzerland": ["CH"], "che": ["CH"], "ch": ["CH"],
    "sweden": ["SE"], "swe": ["SE"], "se": ["SE"],
    "norway": ["NO"], "nor": ["NO"],
    "denmark": ["DK"], "dnk": ["DK"], "dk": ["DK"],
    "finland": ["FI"], "fin": ["FI"], "fi": ["FI"],
    "poland": ["PL"], "pol": ["PL"], "pl": ["PL"],
    "turkey": ["TR"], "turkiye": ["TR"], "tur": ["TR"], "tr": ["TR"],
    "saudi arabia": ["SA"], "sau": ["SA"], "ksa": ["SA"],
    "united arab emirates": ["AE"], "uae": ["AE"], "ae": ["AE"],
    "argentina": ["AR"], "arg": ["AR"], "ar": ["AR"],
    "thailand": ["TH"], "tha": ["TH"], "th": ["TH"],
    "vietnam": ["VN"], "vnm": ["VN"], "vn": ["VN"],
    "malaysia": ["MY"], "mys": ["MY"], "my": ["MY"],
    "philippines": ["PH"], "phl": ["PH"], "ph": ["PH"],
    "new zealand": ["NZ"], "nzl": ["NZ"], "nz": ["NZ"],
    "ireland": ["IE"], "irl": ["IE"], "ie": ["IE"],
    "portugal": ["PT"], "prt": ["PT"], "pt": ["PT"],
    "belgium": ["BE"], "bel": ["BE"], "be": ["BE"],
    "austria": ["AT"], "aut": ["AT"],
    "egypt": ["EG"], "egy": ["EG"], "eg": ["EG"],
    "nigeria": ["NG"], "nga": ["NG"], "ng": ["NG"],
    "pakistan": ["PK"], "pak": ["PK"], "pk": ["PK"],
    "bangladesh": ["BD"], "bgd": ["BD"], "bd": ["BD"],
}


def _resolve_country_iso(val: str) -> list[str]:
    """Resolve explicit country names or country codes to ISO-2 codes (excludes generic regions)."""
    val_clean = str(val).strip().lower()
    if not val_clean:
        return []
    if val_clean in _COUNTRY_MAP:
        return _COUNTRY_MAP[val_clean]
    for k, codes in _COUNTRY_MAP.items():
        if len(k) >= 4 and re.search(rf"(?<!\w){re.escape(k)}(?!\w)", val_clean):
            return codes
    return []


def _resolve_to_iso(val: str) -> list[str]:
    val_clean = str(val).strip().lower()
    if val_clean == "north":
        return ["US", "CA", "GL"]
    elif val_clean == "west":
        return ["GB", "FR", "DE", "ES", "IT"]
    elif val_clean == "east":
        return ["IN", "CN", "JP", "KR"]
    elif val_clean == "south":
        return ["ZA", "AU", "BR", "AR"]
    return _resolve_country_iso(val_clean)


def comparison_to_chart(comparison: dict, chart_type: str = "bar") -> dict:
    if "error" in comparison:
        return {"error": comparison["error"]}
    ranking = comparison["ranking"]
    ds_label = comparison["metric"]
    if comparison.get("filter_val"):
        ds_label = f"{comparison['metric']} ({comparison['filter_val']})"
    
    if chart_type == "map":
        map_data = {}
        for r in ranking:
            val = r[comparison["dimension"]]
            metric_val = r[comparison["metric"]]
            codes = _resolve_to_iso(val)
            for code in codes:
                map_data[code] = metric_val
        return {
            "type": "map",
            "dimension": comparison["dimension"],
            "metric": comparison["metric"],
            "map_data": map_data
        }

    return {
        "type": chart_type,
        "labels": [r[comparison["dimension"]] for r in ranking],
        "datasets": [{
            "label": ds_label,
            "data": [r[comparison["metric"]] for r in ranking],
        }],
    }


def anomalies_to_chart(series_values: list[float], series_labels: list[str], anomaly_indices: list[int]) -> dict:
    return {
        "type": "scatter",
        "labels": series_labels,
        "datasets": [
            {"label": "Values", "data": series_values},
            {"label": "Anomalies", "data": [
                series_values[i] if i in anomaly_indices else None for i in range(len(series_values))
            ]},
        ],
    }


def forecast_to_chart(historical_periods: list, historical_values: list, forecast_periods: list, forecast_values: list, metric: str) -> dict:
    return {
        "type": "line",
        "labels": historical_periods + forecast_periods,
        "datasets": [
            {"label": f"{metric} (actual)", "data": historical_values + [None] * len(forecast_periods)},
            {"label": f"{metric} (forecast)", "data": [None] * len(historical_values) + forecast_values},
        ],
    }


def kpi_cards(kpis: dict) -> list[dict]:
    """Formats raw KPI dict into display-ready cards for the dashboard."""
    label_map = {
        "total_revenue": ("Total revenue", "currency"),
        "avg_revenue": ("Avg revenue / row", "currency"),
        "total_profit": ("Total profit", "currency"),
        "avg_profit": ("Avg profit / row", "currency"),
        "total_orders": ("Total orders", "number"),
        "unique_customers": ("Unique customers", "number"),
        "row_count": ("Records analyzed", "number"),
    }
    cards = []
    for key, value in kpis.items():
        title, fmt = label_map.get(key, (key.replace("_", " ").title(), "number"))
        cards.append({"key": key, "title": title, "value": value, "format": fmt})
    return cards
