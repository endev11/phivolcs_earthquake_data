from pathlib import Path

import pandas as pd
from dash import Dash, dcc, html
import plotly.express as px


BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "data" / "phivolcs_clean_master.parquet"


## Load and process data
df = pd.read_parquet(
    DATA_FILE,
    engine="pyarrow",
)

df["Datetime_Parsed"] = pd.to_datetime(
    df["Datetime_Parsed"],
    errors="coerce",
)

df["Datetime_Display"] = (
    df["Datetime_Parsed"]
    .dt.strftime("%d %B %Y - %I:%M %p")
)

numeric_columns = [
    "Latitude",
    "Longitude",
    "Magnitude",
    "Depth",
    "Bubble_Radius",
]

for column in numeric_columns:
    df[column] = pd.to_numeric(
        df[column],
        errors="coerce",
    )

df = df.dropna(
    subset=[
        "Latitude",
        "Longitude",
        "Magnitude",
        "Bubble_Radius",
    ]
).copy()


app = Dash(__name__)

# For Gunicorn
server = app.server

# Plotly Express scatter mapbox
fig = px.scatter_map(
    df,
    lat="Latitude",
    lon="Longitude",
    size="Bubble_Radius",
    size_max=30,
    color="Magnitude",
    hover_name="Location",
    hover_data={
        "Depth": True,
        "Magnitude": True,
        "Datetime_Display": True,
        "Latitude": False,
        "Longitude": False,
        "Bubble_Radius": False,
    },
    labels={
        "Datetime_Display": "Date and Time",
    },
    zoom=5,
    center={
        "lat": 12.8797,
        "lon": 121.7740,
    },
    height=700,
    map_style="carto-positron",
    title="PHIVOLCS Earthquake Map",
)


app.layout = html.Div([
    html.H1("PHIVOLCS Earthquake Dashboard"),

    html.P(
        f"Number of earthquake records: {len(df):,}"
    ),

    dcc.Graph(
        figure=fig,
        style={"height": "75vh"},
    ),

    html.Div(
        style={
            "marginTop": "20px",
            "padding": "16px",
            "backgroundColor": "#f8f9fa",
            "border": "1px solid #dcdcdc",
            "borderRadius": "8px",
            "fontSize": "14px",
            "lineHeight": "1.6",
            "color": "#444",
        },
        children=[
            html.P([
                html.Strong("Data source: "),
                html.A(
                    "DOST-PHIVOLCS Earthquake Information",
                    href="https://earthquake.phivolcs.dost.gov.ph/",
                    target="_blank",
                    rel="noopener noreferrer",
                ),
            ]),

            html.P(
                [
                    html.Strong("Disclaimer: "),
                    "This dashboard is an independent visualization of publicly "
                    "available earthquake information. It is intended for general "
                    "reference, education, and exploratory analysis only. The data "
                    "may contain delays, omissions, formatting changes, or processing "
                    "errors introduced during collection and preparation. Users "
                    "should verify earthquake details, official bulletins, hazard "
                    "information, and safety guidance directly with DOST-PHIVOLCS "
                    "before making decisions or relying on the information presented "
                    "in this dashboard."
                ],
                style={"marginBottom": "0"},
            ),
        ],
    ),
])


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=8050,
        debug=False,
    )