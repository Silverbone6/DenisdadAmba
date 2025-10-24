import pandas as pd
import geopandas as gpd
import json
from shapely.geometry import shape
import folium
from folium import Choropleth
import numpy as np

df = pd.read_csv("src\data_caba_2022.csv")

df["geometry"] = df["Geometría en GeoJSON"].apply(lambda x: shape(json.loads(x)))

gdf = gpd.GeoDataFrame(df, geometry="geometry", crs="EPSG:4326")

gdf["densidad"] = gdf["Población total"] / gdf["Superficie en km2"]

gdf = gdf.rename(columns={"Código de radio.": "codigo_radio"})
gdf["codigo_radio"] = gdf["codigo_radio"].astype(str)

m = folium.Map(location=[-34.61, -58.38], zoom_start=12, tiles="CartoDB positron")

bins = list(np.percentile(gdf["densidad"], [0, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100]))

Choropleth(
    geo_data=gdf.to_json(),
    data=gdf,
    columns=["codigo_radio", "densidad"],
    key_on="feature.properties.codigo_radio",
    fill_color="YlOrRd",
    bins=bins,
    fill_opacity=0.8,
    line_opacity=0.4,
    legend_name="Habitantes por km² (percentiles)",
).add_to(m)

for _, r in gdf.iterrows():
    popup = (
        f"<b>Radio:</b> {r['codigo_radio']}<br>"
        f"<b>Población total:</b> {r['Población total']}<br>"
        f"<b>Densidad:</b> {r['densidad']:.1f} hab/km²<br>"
        f"<b>Comuna:</b> {r['Nombre de departamentos/comuna']}"
    )
    folium.Popup(popup, max_width=250).add_to(
        folium.GeoJson(r["geometry"], style_function=lambda x: {"fillOpacity": 0})
    )

m.save("mapa_densidad.html")

print("✅ Mapa generado: abrí 'mapa_densidad.html' en tu navegador.")