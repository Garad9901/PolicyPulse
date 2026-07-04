"""
PolicyPulse — Map View Component
India choropleth map using Plotly.
"""

import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import json
from pathlib import Path
from loguru import logger


# State name to ISO code mapping for Plotly
STATE_ISO = {
    "Andhra Pradesh": "IN-AP", "Arunachal Pradesh": "IN-AR", "Assam": "IN-AS",
    "Bihar": "IN-BR", "Chhattisgarh": "IN-CT", "Goa": "IN-GA",
    "Gujarat": "IN-GJ", "Haryana": "IN-HR", "Himachal Pradesh": "IN-HP",
    "Jharkhand": "IN-JH", "Karnataka": "IN-KA", "Kerala": "IN-KL",
    "Madhya Pradesh": "IN-MP", "Maharashtra": "IN-MH", "Manipur": "IN-MN",
    "Meghalaya": "IN-ML", "Mizoram": "IN-MZ", "Nagaland": "IN-NL",
    "Odisha": "IN-OR", "Punjab": "IN-PB", "Rajasthan": "IN-RJ",
    "Sikkim": "IN-SK", "Tamil Nadu": "IN-TN", "Telangana": "IN-TG",
    "Tripura": "IN-TR", "Uttar Pradesh": "IN-UP", "Uttarakhand": "IN-UT",
    "West Bengal": "IN-WB", "Jammu & Kashmir": "IN-JK", "Ladakh": "IN-LA",
    "Delhi": "IN-DL", "Puducherry": "IN-PY", "Chandigarh": "IN-CH",
    "Andaman & Nicobar": "IN-AN", "Dadra & Nagar Haveli": "IN-DN",
    "Lakshadweep": "IN-LD",
}


def india_choropleth(
    state_data: pd.DataFrame,
    value_col: str,
    title: str = "India Map",
    colorscale: str = "Viridis",
    state_name_col: str = "state_name",
) -> go.Figure:
    """Render an India choropleth map at state level using scatter_geo.
    
    Since Plotly doesn't include India state GeoJSON natively,
    this uses scatter_geo with state centroids for a bubble-map style.
    """
    # State centroids (approximate lat/lon)
    centroids = {
        "Andhra Pradesh": (15.9, 79.7), "Arunachal Pradesh": (27.1, 93.6),
        "Assam": (26.2, 92.9), "Bihar": (25.1, 85.3),
        "Chhattisgarh": (21.3, 81.7), "Goa": (15.3, 74.0),
        "Gujarat": (22.3, 71.2), "Haryana": (29.1, 76.1),
        "Himachal Pradesh": (31.1, 77.2), "Jharkhand": (23.6, 85.3),
        "Karnataka": (15.3, 75.7), "Kerala": (10.9, 76.3),
        "Madhya Pradesh": (23.5, 78.6), "Maharashtra": (19.7, 75.7),
        "Manipur": (24.7, 93.9), "Meghalaya": (25.5, 91.4),
        "Mizoram": (23.2, 92.9), "Nagaland": (26.2, 94.6),
        "Odisha": (20.9, 84.3), "Punjab": (31.1, 75.3),
        "Rajasthan": (27.0, 74.2), "Sikkim": (27.5, 88.5),
        "Tamil Nadu": (11.1, 78.7), "Telangana": (18.1, 79.0),
        "Tripura": (23.9, 91.9), "Uttar Pradesh": (26.8, 80.9),
        "Uttarakhand": (30.1, 79.0), "West Bengal": (22.6, 88.4),
        "Jammu & Kashmir": (33.8, 76.6), "Ladakh": (34.2, 77.6),
        "Delhi": (28.7, 77.1), "Puducherry": (11.9, 79.8),
        "Chandigarh": (30.7, 76.8), "Andaman & Nicobar": (11.7, 92.7),
        "Dadra & Nagar Haveli": (20.3, 73.0), "Lakshadweep": (10.6, 72.6),
    }

    data = state_data.copy()
    data["lat"] = data[state_name_col].map(lambda x: centroids.get(x, (20, 78))[0])
    data["lon"] = data[state_name_col].map(lambda x: centroids.get(x, (20, 78))[1])

    # Normalize size
    max_val = data[value_col].max()
    min_val = data[value_col].min()
    if max_val > min_val:
        data["bubble_size"] = (
            (data[value_col] - min_val) / (max_val - min_val) * 40 + 8
        )
    else:
        data["bubble_size"] = 20

    fig = go.Figure()

    fig.add_trace(go.Scattergeo(
        lat=data["lat"],
        lon=data["lon"],
        text=data[state_name_col] + "<br>" + value_col + ": " + data[value_col].round(2).astype(str),
        marker=dict(
            size=data["bubble_size"],
            color=data[value_col],
            colorscale=colorscale,
            colorbar=dict(title=value_col, tickfont=dict(color="#94A3B8")),
            line=dict(width=1, color="rgba(255,255,255,0.3)"),
            opacity=0.85,
        ),
        hoverinfo="text",
    ))

    fig.update_geos(
        visible=True,
        resolution=50,
        scope="asia",
        center=dict(lat=22, lon=82),
        projection_scale=4.5,
        showcoastlines=True,
        coastlinecolor="rgba(148, 163, 184, 0.3)",
        showland=True,
        landcolor="rgba(15, 23, 42, 0.8)",
        showocean=True,
        oceancolor="rgba(15, 23, 42, 1)",
        showlakes=False,
        showcountries=True,
        countrycolor="rgba(148, 163, 184, 0.2)",
    )

    fig.update_layout(
        title=dict(text=title, font=dict(size=16, color="#E2E8F0")),
        paper_bgcolor="rgba(0,0,0,0)",
        geo=dict(bgcolor="rgba(0,0,0,0)"),
        margin=dict(l=0, r=0, t=50, b=0),
        height=550,
    )

    return fig
