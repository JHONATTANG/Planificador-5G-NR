import streamlit as st
import numpy as np
import pandas as pd
import folium
from streamlit_folium import st_folium
import io
import streamlit.components.v1 as components
import json

# =====================================================================
# 1. PAGE SETUP AND DECORATIVE PREMIUM STYLING
# =====================================================================
st.set_page_config(
    page_title="5G NR mmWave Pasto - Planificador de Redes",
    page_icon="📡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium dark theme styling with Outfit font and smooth micro-interactions
st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap" rel="stylesheet">
<style>
    /* Global font styles */
    html, body, [class*="css"], .stMarkdown {
        font-family: 'Outfit', sans-serif;
    }
    
    /* Background and containers */
    .reportview-container {
        background: #0e1117;
        color: #f3f4f6;
    }
    
    /* Custom metric card with HSL-tailored borders and smooth animations */
    .premium-card {
        background: linear-gradient(135deg, rgba(31, 41, 55, 0.7) 0%, rgba(17, 24, 39, 0.9) 100%);
        border: 1px solid rgba(59, 130, 246, 0.2);
        padding: 24px;
        border-radius: 16px;
        text-align: center;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.3), 0 4px 6px -2px rgba(0, 0, 0, 0.05);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        backdrop-filter: blur(10px);
    }
    .premium-card:hover {
        transform: translateY(-4px);
        border-color: rgba(59, 130, 246, 0.6);
        box-shadow: 0 20px 25px -5px rgba(59, 130, 246, 0.1), 0 10px 10px -5px rgba(59, 130, 246, 0.04);
    }
    .premium-value {
        font-size: 2.2rem;
        font-weight: 700;
        background: linear-gradient(to right, #3b82f6, #60a5fa);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 8px;
    }
    .premium-title {
        font-size: 0.85rem;
        color: #9ca3af;
        text-transform: uppercase;
        letter-spacing: 1.5px;
        font-weight: 600;
    }
    .premium-desc {
        font-size: 0.75rem;
        color: #6b7280;
        margin-top: 4px;
    }

    /* Premium headers styling */
    h1, h2, h3 {
        font-weight: 700 !important;
        letter-spacing: -0.5px;
    }
    
    /* Table modifications for dark mode compatibility */
    .stTable table {
        border-collapse: collapse;
        width: 100%;
        color: #ecf0f1;
    }
    .stTable th {
        background-color: #1e293b;
        color: #3b82f6 !important;
        font-weight: bold;
    }
    .stTable td {
        border-bottom: 1px solid #334155;
    }
    
    /* Custom CSS tooltips & warnings */
    .alert-info-box {
        background: rgba(59, 130, 246, 0.1);
        border-left: 4px solid #3b82f6;
        padding: 16px;
        border-radius: 8px;
        margin-bottom: 20px;
    }

    /* Collapsed sidebar trigger button styled as a pulsing floating hamburger FAB */
    div[data-testid="stSidebarCollapse"] button,
    [data-testid="stHeader"] button[data-testid="stSidebarCollapse"] {
        background-color: #1e293b !important;
        border: 1px solid rgba(59, 130, 246, 0.6) !important;
        color: #3b82f6 !important;
        border-radius: 50% !important;
        width: 44px !important;
        height: 44px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
        box-shadow: 0 4px 14px rgba(59, 130, 246, 0.3) !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        cursor: pointer !important;
    }
    div[data-testid="stSidebarCollapse"] button:hover,
    [data-testid="stHeader"] button[data-testid="stSidebarCollapse"]:hover {
        background-color: #3b82f6 !important;
        color: #ffffff !important;
        border-color: #60a5fa !important;
        transform: scale(1.1) rotate(90deg) !important;
        box-shadow: 0 4px 20px rgba(59, 130, 246, 0.6) !important;
    }
    /* Pulsing border animation to guide user focus when collapsed */
    @keyframes pulse-border {
        0% { box-shadow: 0 0 0 0 rgba(59, 130, 246, 0.4); }
        70% { box-shadow: 0 0 0 10px rgba(59, 130, 246, 0); }
        100% { box-shadow: 0 0 0 0 rgba(59, 130, 246, 0); }
    }
    [data-testid="stHeader"] button[data-testid="stSidebarCollapse"] {
        animation: pulse-border 2s infinite !important;
        position: fixed !important;
        top: 10px !important;
        left: 15px !important;
        z-index: 999999 !important;
    }
</style>
""", unsafe_allow_html=True)

# Custom ECharts and ECharts-GL wrapper to run beautifully
def st_echarts_gl(options, height="450px", key=None):
    options_json = json.dumps(options)
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
        <script src="https://cdn.jsdelivr.net/npm/echarts-gl@2.0.9/dist/echarts-gl.min.js"></script>
        <style>
            html, body, #chart-container {{
                width: 100%;
                height: 100%;
                margin: 0;
                padding: 0;
                overflow: hidden;
                background-color: transparent;
            }}
        </style>
    </head>
    <body>
        <div id="chart-container"></div>
        <script type="text/javascript">
            var chartDom = document.getElementById('chart-container');
            var myChart = echarts.init(chartDom, null, {{
                renderer: 'canvas',
                useDirtyRect: false
            }});
            var option = {options_json};
            if (!option.backgroundColor) {{
                option.backgroundColor = 'transparent';
            }}
            myChart.setOption(option);
            window.addEventListener('resize', function() {{
                myChart.resize();
            }});
        </script>
    </body>
    </html>
    """
    st.iframe(html_content, height=int(height.replace("px", "")))

def st_leaflet(lat_mid, lon_mid, lat_min, lon_min, lat_max, lon_max, stations_coords, r_coverage, mode, grid_data, val_col, unit, thresholds, colors_scale, metric_title, height="520px"):
    stations_json = json.dumps(stations_coords)
    filtered_grid = []
    if mode != "sectors":
        for pt in grid_data:
            filtered_grid.append({
                "lat": float(pt["lat"]),
                "lon": float(pt["lon"]),
                "val": float(pt[val_col])
            })
    grid_json = json.dumps(filtered_grid)
    thresholds_json = json.dumps(thresholds)
    colors_json = json.dumps(colors_scale)
    
    # Dynamic grid dimensions based on target resolution in meters
    lat_dist_m = (lat_max - lat_min) * 111111.0
    lon_dist_m = (lon_max - lon_min) * 111111.0 * np.cos(np.radians((lat_min + lat_max) / 2.0))
    step_m = max(5.0, st.session_state.resolucion_m)
    steps_lat = min(80, int(np.ceil(lat_dist_m / step_m)))
    steps_lon = min(80, int(np.ceil(lon_dist_m / step_m)))
    
    # Calculate step size based on dynamic grid dimensions
    d_lat = (lat_max - lat_min) / float(steps_lat - 1)
    d_lon = (lon_max - lon_min) / float(steps_lon - 1)
    half_d_lat = d_lat / 2.0
    half_d_lon = d_lon / 2.0
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>5G Coverage Map</title>
        <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
        <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
        
        <!-- Premium GIS Plugins -->
        <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet.fullscreen/2.0.0/Control.FullScreen.css" />
        <script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet.fullscreen/2.0.0/Control.FullScreen.min.js"></script>
        
        <link rel="stylesheet" href="https://unpkg.com/leaflet-control-geocoder/dist/Control.Geocoder.css" />
        <script src="https://unpkg.com/leaflet-control-geocoder/dist/Control.Geocoder.js"></script>
        
        <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/leaflet-measure@3.1.0/dist/leaflet-measure.css" />
        <script src="https://cdn.jsdelivr.net/npm/leaflet-measure@3.1.0/dist/leaflet-measure.js"></script>
        
        <link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/leaflet.locatecontrol@0.79.0/dist/L.Control.Locate.min.css" />
        <script src="https://cdn.jsdelivr.net/npm/leaflet.locatecontrol@0.79.0/dist/L.Control.Locate.min.js"></script>
        
        <style>
            html, body, #map {{
                width: 100%;
                height: 100%;
                margin: 0;
                padding: 0;
                background-color: #111827;
            }}
            .leaflet-tooltip {{
                background: #1f2937 !important;
                border: 1px solid #374151 !important;
                color: #f3f4f6 !important;
                font-family: 'Outfit', sans-serif !important;
                font-size: 11px !important;
                border-radius: 6px !important;
                box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1) !important;
                padding: 4px 8px !important;
            }}
            /* Aesthetic tuning for dark mode GIS tools */
            .leaflet-control-measure, .leaflet-control-geocoder, .leaflet-bar a {{
                background-color: #1f2937 !important;
                border: 1px solid #374151 !important;
                color: #f3f4f6 !important;
            }}
            .leaflet-control-measure a, .leaflet-control-geocoder a, .leaflet-bar a:hover {{
                background-color: #374151 !important;
                color: #3b82f6 !important;
            }}
            .leaflet-control-measure .tasks {{
                background-color: #111827 !important;
                color: #f3f4f6 !important;
            }}
        </style>
    </head>
    <body>
        <div id="map"></div>
        <script>
            var map = L.map('map', {{
                center: [{lat_mid}, {lon_mid}],
                zoom: 13,
                fullscreenControl: true,
                fullscreenControlOptions: {{
                    position: 'topleft'
                }}
            }});

            // Highly Detailed and Colorful Base Layers
            var osm = L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                attribution: '&copy; OpenStreetMap contributors',
                maxZoom: 19
            }});
            var voyager = L.tileLayer('https://{{s}}.basemaps.cartocdn.com/rastertiles/voyager/{{z}}/{{x}}/{{y}}{{r}}.png', {{
                attribution: '&copy; CartoDB &copy; OpenStreetMap',
                maxZoom: 19
            }});
            var esriStreets = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Street_Map/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
                attribution: 'Tiles &copy; Esri &mdash; Source: Esri',
                maxZoom: 19
            }});
            var esriSatellite = L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}', {{
                attribution: 'Tiles &copy; Esri &mdash; Source: Esri, USDA, USGS, GeoEye',
                maxZoom: 19
            }});
            var topo = L.tileLayer('https://{{s}}.tile.opentopomap.org/{{z}}/{{x}}/{{y}}.png', {{
                maxZoom: 17,
                attribution: 'Map data &copy; OpenStreetMap SRTM'
            }});

            // Add OSM as default highly detailed street map
            osm.addTo(map);

            // Layer Selection Panel
            var baseMaps = {{
                "🗺️ OSM Estándar (Callejero HD)": osm,
                "🗺️ CartoDB Voyager (Colorido)": voyager,
                "🗺️ ESRI Callejero Profesional": esriStreets,
                "🛰️ ESRI Satélite (Imagen Real HD)": esriSatellite,
                "⛰️ OpenTopoMap (Relieve y Curvas)": topo
            }};
            L.control.layers(baseMaps, null, {{ position: 'topleft' }}).addTo(map);

            // Dynamic Scale Ruler
            L.control.scale({{ imperial: false, position: 'bottomleft' }}).addTo(map);

            // Address Search Geocoder
            L.Control.geocoder({{
                defaultMarkGeocode: true,
                position: 'topright',
                placeholder: 'Buscar dirección en Pasto...',
                errorMessage: 'Dirección no encontrada.'
            }}).addTo(map);

            // Ruler Distance & Area Measurement Tool
            var measureControl = new L.Control.Measure({{
                position: 'topright',
                primaryLengthUnit: 'meters',
                secondaryLengthUnit: 'kilometers',
                primaryAreaUnit: 'sqmeters',
                activeColor: '#3b82f6',
                completedColor: '#10b981',
                localization: 'es'
            }});
            measureControl.addTo(map);

            // Device GPS Locate Center Button
            L.control.locate({{
                position: 'topleft',
                strings: {{
                    title: "Centrar en mi ubicación GPS"
                }},
                keepCurrentZoomLevel: true
            }}).addTo(map);

            // Draw study boundary rectangle
            L.rectangle([[{lat_min}, {lon_min}], [{lat_max}, {lon_max}]], {{
                color: "#3b82f6",
                weight: 2.5,
                fill: false,
                dashArray: "4, 6"
            }}).addTo(map);

            // Canvas renderer for high-speed drawing
            var canvasRenderer = L.canvas({{ padding: 0.1 }});
            var gridData = {grid_json};
            var thresholds = {thresholds_json};
            var colors = {colors_json};
            var mode = "{mode}";
            var metricTitle = "{metric_title.split(' ')[0]}";
            var unit = "{unit}";
            
            var halfDLat = {half_d_lat};
            var halfDLon = {half_d_lon};

            function getColor(val) {{
                if (val < thresholds[0]) return colors[0];
                if (val < thresholds[1]) return colors[1];
                if (val < thresholds[2]) return colors[2];
                return colors[3];
            }}

            // Draw grid rectangles if not sector-only mode
            if (mode !== "sectors") {{
                gridData.forEach(function(pt) {{
                    var col = getColor(pt.val);
                    var rect = L.rectangle([
                        [pt.lat - halfDLat, pt.lon - halfDLon],
                        [pt.lat + halfDLat, pt.lon + halfDLon]
                    ], {{
                        stroke: false,
                        fillColor: col,
                        fillOpacity: 0.35,
                        renderer: canvasRenderer
                    }});
                    rect.bindTooltip(metricTitle + ": " + pt.val.toFixed(1) + " " + unit, {{ sticky: true }});
                    rect.addTo(map);
                }});
            }}

            // Draw stations and sectors
            var stations = {stations_json};
            var rCoverage = {r_coverage};

            function getSectorCoords(lat, lon, radius, azimuth, width, numPoints) {{
                var coords = [[lat, lon]];
                var R_earth = 6378137.0;
                var startAngle = azimuth - width / 2.0;
                var endAngle = azimuth + width / 2.0;
                for (var i = 0; i <= numPoints; i++) {{
                    var angle = startAngle + (i * (endAngle - startAngle) / numPoints);
                    var rad = angle * Math.PI / 180.0;
                    var dn = radius * Math.cos(rad);
                    var de = radius * Math.sin(rad);
                    var dlat = dn / R_earth;
                    var dlon = de / (R_earth * Math.cos(lat * Math.PI / 180.0));
                    coords.push([lat + dlat * 180.0 / Math.PI, lon + dlon * 180.0 / Math.PI]);
                }}
                coords.push([lat, lon]);
                return coords;
            }}

            stations.forEach(function(pos, idx) {{
                var name = "gNodeB_Pasto_" + String(idx + 1).padStart(3, '0');
                
                // Add marker as lightweight L.circleMarker drawn directly on Canvas!
                var marker = L.circleMarker([pos[0], pos[1]], {{
                    renderer: canvasRenderer,
                    radius: 6,
                    color: "#1e3a8a",
                    fillColor: "#3b82f6",
                    fillOpacity: 0.85,
                    weight: 2
                }}).addTo(map);
                marker.bindPopup("<b>" + name + "</b><br>Latitud: " + pos[0].toFixed(5) + "<br>Longitud: " + pos[1].toFixed(5) + "<br>Altura: " + {st.session_state.antenna_height} + "m");

                if (mode === "sectors" || mode === "interference") {{
                    // Sector 1 (0 azimuth, Oriented North)
                    var coords1 = getSectorCoords(pos[0], pos[1], rCoverage, 0.0, 180.0, 30);
                    L.polygon(coords1, {{
                        color: "#10b981",
                        fillColor: "#10b981",
                        fillOpacity: 0.12,
                        weight: 1.5,
                        renderer: canvasRenderer
                    }}).bindTooltip(name + " - Sector 1 (Norte)").addTo(map);

                    // Sector 2 (180 azimuth, Oriented South)
                    var coords2 = getSectorCoords(pos[0], pos[1], rCoverage, 180.0, 180.0, 30);
                    L.polygon(coords2, {{
                        color: "#3b82f6",
                        fillColor: "#3b82f6",
                        fillOpacity: 0.12,
                        weight: 1.5,
                        renderer: canvasRenderer
                    }}).bindTooltip(name + " - Sector 2 (Sur)").addTo(map);
                }}
            }});
        </script>
    </body>
    </html>
    """
    st.iframe(html_content, height=int(height.replace("px", "")))

def st_leaflet(lat_mid, lon_mid, lat_min, lon_min, lat_max, lon_max, stations_coords, r_coverage, mode, grid_data, val_col, unit, thresholds, colors_scale, metric_title, height="520px"):
    stations_json = json.dumps(stations_coords)
    filtered_grid = []
    if mode != "sectors":
        for pt in grid_data:
            filtered_grid.append({
                "lat": float(pt["lat"]),
                "lon": float(pt["lon"]),
                "val": float(pt[val_col])
            })
    grid_json = json.dumps(filtered_grid)
    thresholds_json = json.dumps(thresholds)
    colors_json = json.dumps(colors_scale)
    
    # Dynamic grid dimensions based on target resolution in meters
    lat_dist_m = (lat_max - lat_min) * 111111.0
    lon_dist_m = (lon_max - lon_min) * 111111.0 * np.cos(np.radians((lat_min + lat_max) / 2.0))
    step_m = max(5.0, st.session_state.resolucion_m)
    steps_lat = min(80, int(np.ceil(lat_dist_m / step_m)))
    steps_lon = min(80, int(np.ceil(lon_dist_m / step_m)))
    
    # Calculate step size based on dynamic grid dimensions
    d_lat = (lat_max - lat_min) / float(steps_lat - 1)
    d_lon = (lon_max - lon_min) / float(steps_lon - 1)
    half_d_lat = d_lat / 2.0
    half_d_lon = d_lon / 2.0
    
    html_content = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <title>5G Coverage Map</title>
        <link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
        <script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
        <link rel="stylesheet" href="https://api.mapbox.com/mapbox.js/plugins/leaflet-fullscreen/v1.0.1/leaflet.fullscreen.css" />
        <script src="https://api.mapbox.com/mapbox.js/plugins/leaflet-fullscreen/v1.0.1/Leaflet.fullscreen.min.js"></script>
        <style>
            html, body, #map {{
                width: 100%;
                height: 100%;
                margin: 0;
                padding: 0;
                background-color: #111827;
            }}
            .leaflet-tooltip {{
                background: #1f2937 !important;
                border: 1px solid #374151 !important;
                color: #f3f4f6 !important;
                font-family: 'Outfit', sans-serif !important;
                font-size: 11px !important;
                border-radius: 6px !important;
                box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1) !important;
                padding: 4px 8px !important;
            }}
        </style>
    </head>
    <body>
        <div id="map"></div>
        <script>
            var map = L.map('map', {{
                center: [{lat_mid}, {lon_mid}],
                zoom: 13,
                fullscreenControl: true,
                fullscreenControlOptions: {{
                    position: 'topleft'
                }}
            }});

            // Base layers
            var voyager = L.tileLayer('https://{{s}}.basemaps.cartocdn.com/rastertiles/voyager/{{z}}/{{x}}/{{y}}{{r}}.png', {{
                attribution: '&copy; CartoDB &copy; OpenStreetMap'
            }});
            var osm = L.tileLayer('https://{{s}}.tile.openstreetmap.org/{{z}}/{{x}}/{{y}}.png', {{
                attribution: '&copy; OpenStreetMap'
            }});
            var light = L.tileLayer('https://{{s}}.basemaps.cartocdn.com/light_all/{{z}}/{{x}}/{{y}}{{r}}.png', {{
                attribution: '&copy; CartoDB'
            }});

            // Add default layer
            voyager.addTo(map);

            // Add layer control
            var baseMaps = {{
                "🗺️ Mapa Voyager (Colorido y Detallado)": voyager,
                "🗺️ Mapa OSM Estándar (Calles)": osm,
                "🗺️ Mapa Positron Claro (Gris)": light
            }};
            L.control.layers(baseMaps).addTo(map);

            // Draw study boundary
            L.rectangle([[{lat_min}, {lon_min}], [{lat_max}, {lon_max}]], {{
                color: "#3b82f6",
                weight: 2,
                fill: false
            }}).addTo(map);

            // Canvas renderer for high-speed drawing
            var canvasRenderer = L.canvas({{ padding: 0.1 }});
            var gridData = {grid_json};
            var thresholds = {thresholds_json};
            var colors = {colors_json};
            var mode = "{mode}";
            var metricTitle = "{metric_title.split(' ')[0]}";
            var unit = "{unit}";
            
            var halfDLat = {half_d_lat};
            var halfDLon = {half_d_lon};

            function getColor(val) {{
                if (val < thresholds[0]) return colors[0];
                if (val < thresholds[1]) return colors[1];
                if (val < thresholds[2]) return colors[2];
                return colors[3];
            }}

            // Draw grid rectangles if not sector-only mode
            if (mode !== "sectors") {{
                gridData.forEach(function(pt) {{
                    var col = getColor(pt.val);
                    var rect = L.rectangle([
                        [pt.lat - halfDLat, pt.lon - halfDLon],
                        [pt.lat + halfDLat, pt.lon + halfDLon]
                    ], {{
                        stroke: false,
                        fillColor: col,
                        fillOpacity: 0.35,
                        renderer: canvasRenderer
                    }});
                    rect.bindTooltip(metricTitle + ": " + pt.val.toFixed(1) + " " + unit, {{ sticky: true }});
                    rect.addTo(map);
                }});
            }}

            // Draw stations and sectors
            var stations = {stations_json};
            var rCoverage = {r_coverage};

            function getSectorCoords(lat, lon, radius, azimuth, width, numPoints) {{
                var coords = [[lat, lon]];
                var R_earth = 6378137.0;
                var startAngle = azimuth - width / 2.0;
                var endAngle = azimuth + width / 2.0;
                for (var i = 0; i <= numPoints; i++) {{
                    var angle = startAngle + (i * (endAngle - startAngle) / numPoints);
                    var rad = angle * Math.PI / 180.0;
                    var dn = radius * Math.cos(rad);
                    var de = radius * Math.sin(rad);
                    var dlat = dn / R_earth;
                    var dlon = de / (R_earth * Math.cos(lat * Math.PI / 180.0));
                    coords.push([lat + dlat * 180.0 / Math.PI, lon + dlon * 180.0 / Math.PI]);
                }}
                coords.push([lat, lon]);
                return coords;
            }}

            stations.forEach(function(pos, idx) {{
                var name = "gNodeB_Pasto_" + String(idx + 1).padStart(3, '0');
                
                // Add marker as lightweight L.circleMarker drawn directly on Canvas!
                var marker = L.circleMarker([pos[0], pos[1]], {{
                    renderer: canvasRenderer,
                    radius: 5,
                    color: "#1e3a8a",
                    fillColor: "#3b82f6",
                    fillOpacity: 0.85,
                    weight: 1.5
                }}).addTo(map);
                marker.bindPopup("<b>" + name + "</b><br>Latitud: " + pos[0].toFixed(5) + "<br>Longitud: " + pos[1].toFixed(5) + "<br>Altura: 25m");

                if (mode === "sectors" || mode === "interference") {{
                    // Sector 1 (0 azimuth, Oriented North)
                    var coords1 = getSectorCoords(pos[0], pos[1], rCoverage, 0.0, 180.0, 30);
                    L.polygon(coords1, {{
                        color: "#10b981",
                        fillColor: "#10b981",
                        fillOpacity: 0.12,
                        weight: 1,
                        renderer: canvasRenderer
                    }}).bindTooltip(name + " - Sector 1 (Norte)").addTo(map);

                    // Sector 2 (180 azimuth, Oriented South)
                    var coords2 = getSectorCoords(pos[0], pos[1], rCoverage, 180.0, 180.0, 30);
                    L.polygon(coords2, {{
                        color: "#3b82f6",
                        fillColor: "#3b82f6",
                        fillOpacity: 0.12,
                        weight: 1,
                        renderer: canvasRenderer
                    }}).bindTooltip(name + " - Sector 2 (Sur)").addTo(map);
                }}
            }});
        </script>
    </body>
    </html>
    """
    st.iframe(html_content, height=int(height.replace("px", "")))

# =====================================================================
# 2. SESSION STATE STATEFUL PATTERNS DEFINITION
# =====================================================================
# Keep parameters and base station setups stable across tab swaps
if "lat_min" not in st.session_state:
    st.session_state.lat_min = 1.1850
if "lat_max" not in st.session_state:
    st.session_state.lat_max = 1.2350
if "lon_min" not in st.session_state:
    st.session_state.lon_min = -77.3100
if "lon_max" not in st.session_state:
    st.session_state.lon_max = -77.2500
if "freq_ghz" not in st.session_state:
    st.session_state.freq_ghz = 31.2
if "bw_mhz" not in st.session_state:
    st.session_state.bw_mhz = 400.0
if "numerology" not in st.session_state:
    st.session_state.numerology = 3
if "tx_power_dl" not in st.session_state:
    st.session_state.tx_power_dl = 42.0
if "tx_power_ul" not in st.session_state:
    st.session_state.tx_power_ul = 22.0
if "gain_dl_bs" not in st.session_state:
    st.session_state.gain_dl_bs = 18.0
if "gain_ul_bs" not in st.session_state:
    st.session_state.gain_ul_bs = 2.0
if "feeder_loss" not in st.session_state:
    st.session_state.feeder_loss = 2.0
if "noise_figure" not in st.session_state:
    st.session_state.noise_figure = 5.0
if "sinr_min" not in st.session_state:
    st.session_state.sinr_min = 7.5
if "antenna_height" not in st.session_state:
    st.session_state.antenna_height = 25.0
if "mimo_enabled" not in st.session_state:
    st.session_state.mimo_enabled = True
if "rain_rate" not in st.session_state:
    st.session_state.rain_rate = 30
if "building_loss" not in st.session_state:
    st.session_state.building_loss = 20.0
if "criterio_red" not in st.session_state:
    st.session_state.criterio_red = "Línea de Vista (LoS) - Espaciado Abierto"
if "r_custom" not in st.session_state:
    st.session_state.r_custom = 108.8
if "shadowing_margin" not in st.session_state:
    st.session_state.shadowing_margin = 7.5
if "body_loss" not in st.session_state:
    st.session_state.body_loss = 3.0
if "interference_margin" not in st.session_state:
    st.session_state.interference_margin = 2.0
if "apply_urban_mask" not in st.session_state:
    st.session_state.apply_urban_mask = True
if "resolucion_m" not in st.session_state:
    st.session_state.resolucion_m = 25.0

# =====================================================================
# 3. SIDEBAR CONFIGURATION FORM (⚡ PREVENTS LAG, ONLY CALCULATES ON SUBMIT)
# =====================================================================
st.sidebar.title("📡 Planificador 5G NR")

with st.sidebar.form(key="planificador_config_form"):
    st.markdown("### 🛠️ Parámetros de Red y Área")
    
    # 1. Geographic boundaries
    lat_min_in = st.number_input("Latitud Mínima", value=st.session_state.lat_min, format="%.4f")
    lat_max_in = st.number_input("Latitud Máxima", value=st.session_state.lat_max, format="%.4f")
    lon_min_in = st.number_input("Longitud Mínima", value=st.session_state.lon_min, format="%.4f")
    lon_max_in = st.number_input("Longitud Máxima", value=st.session_state.lon_max, format="%.4f")
    
    # 2. RF channels
    freq_ghz_in = st.slider("Frecuencia Central (GHz) [Banda: 29.0 a 33.4 GHz]", 29.0, 33.4, st.session_state.freq_ghz, step=0.1)
    bw_mhz_in = st.number_input("Ancho de Banda Canal (MHz)", value=st.session_state.bw_mhz, step=50.0)
    numerology_in = st.selectbox("Numerología (μ)", [1, 2, 3], index=st.session_state.numerology-1)
    
    # 3. Powers and Losses
    tx_power_dl_in = st.number_input("Potencia Tx DL gNodeB (dBm)", value=st.session_state.tx_power_dl)
    tx_power_ul_in = st.number_input("Potencia Tx UL UE (dBm)", value=st.session_state.tx_power_ul)
    gain_dl_bs_in = st.number_input("Ganancia Antena DL BS (dBi)", value=st.session_state.gain_dl_bs)
    gain_ul_bs_in = st.number_input("Ganancia Antena UL BS (dBi)", value=st.session_state.gain_ul_bs)
    feeder_loss_in = st.number_input("Pérdidas de Feeder (dB)", value=st.session_state.feeder_loss)
    noise_figure_in = st.number_input("Factor de Ruido Rx (dB)", value=st.session_state.noise_figure)
    sinr_min_in = st.number_input("SINR Mínima Requerida (dB)", value=st.session_state.sinr_min)
    antenna_height_in = st.number_input("Altura Antena gNodeB (m)", value=st.session_state.antenna_height, min_value=10.0, max_value=80.0, step=1.0)
    
    # 4. MIMO and Weather
    mimo_enabled_in = st.checkbox("MIMO Activo (DL 64x4, UL 2x4)", value=st.session_state.mimo_enabled)
    rain_rate_in = st.slider("Intensidad de Lluvia (mm/h)", 0, 100, st.session_state.rain_rate)
    building_loss_in = st.number_input("Pérdida por Edificios / Penetración (dB)", value=st.session_state.building_loss)
    
    criterio_red_in = st.selectbox(
        "Planificación Hexagonal",
        ["Línea de Vista (LoS) - Espaciado Abierto", "Sin Línea de Vista (NLoS) - Espaciado Denso", "Radio de Cobertura Personalizado"],
        index=["Línea de Vista (LoS) - Espaciado Abierto", "Sin Línea de Vista (NLoS) - Espaciado Denso", "Radio de Cobertura Personalizado"].index(st.session_state.criterio_red)
    )
    r_custom_in = st.number_input("Radio Hexagonal Personalizado (m)", value=st.session_state.r_custom)
    
    st.markdown("### 🛡️ Márgenes y Resolución de Cobertura")
    shadowing_margin_in = st.number_input("Margen Desvanecimiento / Shadowing (dB)", value=st.session_state.shadowing_margin, step=0.5)
    body_loss_in = st.number_input("Pérdidas Corporales / Body Loss (dB)", value=st.session_state.body_loss, step=0.5)
    interference_margin_in = st.number_input("Margen Interferencia Co-canal (dB)", value=st.session_state.interference_margin, step=0.5)
    apply_urban_mask_in = st.checkbox("Acotar a Valle Urbano de Pasto (Mask)", value=st.session_state.apply_urban_mask)
    resolucion_m_in = st.slider("Resolución de Píxeles de Cobertura (m)", 5, 100, int(st.session_state.resolucion_m), step=5)
    
    calculate_button = st.form_submit_button(label="⚡ Calcular Despliegue")

# Handle heavy calculation update only upon form submit clicks
if calculate_button:
    st.session_state.lat_min = lat_min_in
    st.session_state.lat_max = lat_max_in
    st.session_state.lon_min = lon_min_in
    st.session_state.lon_max = lon_max_in
    st.session_state.freq_ghz = freq_ghz_in
    st.session_state.bw_mhz = bw_mhz_in
    st.session_state.numerology = numerology_in
    st.session_state.tx_power_dl = tx_power_dl_in
    st.session_state.tx_power_ul = tx_power_ul_in
    st.session_state.gain_dl_bs = gain_dl_bs_in
    st.session_state.gain_ul_bs = gain_ul_bs_in
    st.session_state.feeder_loss = feeder_loss_in
    st.session_state.noise_figure = noise_figure_in
    st.session_state.sinr_min = sinr_min_in
    st.session_state.antenna_height = antenna_height_in
    st.session_state.mimo_enabled = mimo_enabled_in
    st.session_state.rain_rate = rain_rate_in
    st.session_state.building_loss = building_loss_in
    st.session_state.criterio_red = criterio_red_in
    st.session_state.r_custom = r_custom_in
    st.session_state.shadowing_margin = shadowing_margin_in
    st.session_state.body_loss = body_loss_in
    st.session_state.interference_margin = interference_margin_in
    st.session_state.apply_urban_mask = apply_urban_mask_in
    st.session_state.resolucion_m = float(resolucion_m_in)
    st.rerun()

# =====================================================================
# 4. MATHEMATICAL EQUATIONS AND PROPAGATION FUNCTIONS
# =====================================================================

def calculate_thermal_noise_power(bandwidth_mhz, noise_figure_db):
    """
    Calculates thermal noise power in dBm.
    Formula: N = k * T * B * F
    N (dBm) = -174 + 10 * log10(Bandwidth in Hz) + NoiseFigure (dB)
    """
    k_t_dbm_hz = -174.0  # Thermal noise density at 290 Kelvin (dBm/Hz)
    bandwidth_hz = bandwidth_mhz * 1e6
    noise_power_dbm = k_t_dbm_hz + 10 * np.log10(bandwidth_hz) + noise_figure_db
    return noise_power_dbm

def calculate_itu_p1411_path_loss(distance_m, freq_ghz, env_type="los"):
    """
    ITU-R P.1411 Site-general propagation model for urban/suburban environments.
    Formula: PL = 10 * alpha * log10(d) + beta + 10 * gamma * log10(f) + N(0, sigma)
    """
    if env_type == "los":
        alpha = 2.12
        beta = 29.2
        gamma = 2.11
    else:
        alpha = 4.00
        beta = 10.2
        gamma = 2.30
        
    d = max(1.0, distance_m)  # Avoid log10(0)
    pl = 10 * alpha * np.log10(d) + beta + 10 * gamma * np.log10(freq_ghz)
    return pl

def calculate_rain_attenuation(rain_rate_mm_h, freq_ghz):
    """
    ITU-R P.838 approximation for rain attenuation coefficient (dB/km).
    """
    if rain_rate_mm_h <= 0:
        return 0.0
    k_r = 0.224
    alpha_r = 1.012
    attenuation_db_km = k_r * (rain_rate_mm_h ** alpha_r)
    return attenuation_db_km / 1000.0  # Convert to dB/meter

def get_antenna_horizontal_pattern(angle_deg, azimuth_deg, front_to_back_ratio=25.0, half_power_beamwidth=90.0):
    """
    Models the horizontal radiation pattern of a sectorized directional beamforming antenna.
    """
    phi = (angle_deg - azimuth_deg + 180) % 360 - 180
    attenuation = 12 * (phi / half_power_beamwidth) ** 2
    gain_loss = -min(attenuation, front_to_back_ratio)
    return gain_loss

def get_mcs_modulation_and_rate(sinr_db):
    """
    Maps the local SINR to a standard 5G NR MCS, modulation order Q_m, and coding rate R.
    Ref: 3GPP TS 38.214 (MCS Table 1/2)
    """
    if sinr_db < 0.0:
        return 0, 0.0, "Sin Cobertura"
    elif sinr_db < 4.0:
        return 2, 0.25, "QPSK (R=1/4)"
    elif sinr_db < 8.0:
        return 2, 0.50, "QPSK (R=1/2)"
    elif sinr_db < 12.0:
        return 4, 0.48, "16QAM (R=1/2)"
    elif sinr_db < 16.0:
        return 4, 0.75, "16QAM (R=3/4)"
    elif sinr_db < 20.0:
        return 6, 0.70, "64QAM (R=2/3)"
    elif sinr_db < 24.0:
        return 6, 0.85, "64QAM (R=5/6)"
    else:
        return 8, 0.925, "256QAM (R=9/10)"

def calculate_real_throughput_mbps(layers, q_m, coding_rate, rbs, numerology, sym_ratio, oh_factor):
    """
    Calculates throughput in Mbps according to standard 3GPP TS 38.306 formula.
    """
    if q_m == 0:
        return 0.0
    slot_duration_ms = 1.0 / (2 ** (numerology - 1))
    subcarriers = rbs * 12
    slots_per_sec = 1000.0 / slot_duration_ms
    symbols_per_sec = subcarriers * 14 * slots_per_sec
    
    throughput_bps = layers * q_m * coding_rate * symbols_per_sec * (1 - oh_factor) * sym_ratio
    return throughput_bps / 1e6

# =====================================================================
# 5. GEO-SPATIAL WORKINGS (HEX GRID & SECTOR POLYGONS)
# =====================================================================

def get_sector_polygon_coords(lat, lon, radius, azimuth_deg, width_deg=180.0, num_points=30):
    """
    Generates circular wedge coordinates representing an antenna sector's coverage area.
    """
    R_earth = 6378137.0  # Earth radius in meters
    coords = [[lat, lon]]
    start_angle = azimuth_deg - width_deg / 2.0
    end_angle = azimuth_deg + width_deg / 2.0
    
    for angle in np.linspace(start_angle, end_angle, num_points):
        rad = np.radians(angle)
        dn = radius * np.cos(rad)
        de = radius * np.sin(rad)
        dlat = dn / R_earth
        dlon = de / (R_earth * np.cos(np.radians(lat)))
        coords.append([lat + np.degrees(dlat), lon + np.degrees(dlon)])
    coords.append([lat, lon])
    return coords

def generate_hex_grid_stations(lat_min, lat_max, lon_min, lon_max, r_coverage):
    """
    Generates a coverage hexagonal layout within Pasto boundaries.
    """
    lat_mid = (lat_min + lat_max) / 2.0
    meters_per_lat = 111111.0
    meters_per_lon = 111111.0 * np.cos(np.radians(lat_mid))
    
    width_m = (lon_max - lon_min) * meters_per_lon
    height_m = (lat_max - lat_min) * meters_per_lat
    
    d_site = np.sqrt(3) * r_coverage
    stations = []
    
    x_start = -r_coverage
    x_end = width_m + r_coverage
    y_start = -r_coverage
    y_end = height_m + r_coverage
    
    x_steps = int(np.ceil((x_end - x_start) / d_site)) + 1
    y_steps = int(np.ceil((y_end - y_start) / (1.5 * r_coverage))) + 1
    
    for r in range(y_steps):
        y = y_start + r * 1.5 * r_coverage
        offset = (d_site / 2.0) if (r % 2 == 1) else 0.0
        for c in range(x_steps):
            x = x_start + c * d_site + offset
            if x <= x_end and y <= y_end:
                lat = lat_min + (y / meters_per_lat)
                lon = lon_min + (x / meters_per_lon)
                if st.session_state.apply_urban_mask:
                    # Apply elliptical urban valley mask representing Pasto urban boundaries
                    lat_mid = (lat_min + lat_max) / 2.0
                    lon_mid = (lon_min + lon_max) / 2.0
                    ellipse_val = ((lat - lat_mid) / (lat_max - lat_min))**2 + ((lon - lon_mid) / (lon_max - lon_min))**2
                    if ellipse_val <= 0.27:
                        stations.append((lat, lon))
                else:
                    stations.append((lat, lon))
    return stations

# =====================================================================
# 6. HIGH PERFORMANCE SPINNER-BACKED CACHED GRID COMPUTATION
# =====================================================================
# This function calculates the grid and overlaps once.
# It includes a dynamic progress bar for a premium, responsive UI.
def get_cached_grid_points(lat_min, lat_max, lon_min, lon_max, stations_coords_tuple, freq_ghz, bw_mhz, tx_power_dl, tx_power_ul, gain_dl_bs, gain_ul_bs, feeder_loss, noise_figure, sinr_min, mimo_enabled, rain_rate, building_loss, numerology):
    
    # 3GPP Overhead and Resource Block allocations
    rbs_map = {1: 1060, 2: 512, 3: 264}
    num_rbs = rbs_map[numerology]
    total_re = num_rbs * 12
    rsrp_power_ratio_db = 10 * np.log10(total_re)
    
    # Thermal noise computations
    thermal_noise_dbm = -174.0 + 10 * np.log10(bw_mhz * 1e6) + noise_figure
    noise_power_re_dbm = thermal_noise_dbm - rsrp_power_ratio_db
    
    # Atmospheric attenuation per meter
    gas_loss_db_km = 0.12
    rain_loss_db_km = calculate_rain_attenuation(rain_rate, freq_ghz) * 1000.0
    total_atmos_loss_db_m = (gas_loss_db_km + rain_loss_db_km) / 1000.0
    
    # MIMO settings
    mimo_gain = 2.2 if mimo_enabled else 0.0
    dl_layers = 4 if mimo_enabled else 1
    ul_layers = 2 if mimo_enabled else 1
    gain_ue = 2.0  # Terminal omni antenna dBi
    
    # Dynamic grid dimensions based on target resolution in meters
    lat_dist_m = (lat_max - lat_min) * 111111.0
    lon_dist_m = (lon_max - lon_min) * 111111.0 * np.cos(np.radians((lat_min + lat_max) / 2.0))
    step_m = max(5.0, st.session_state.resolucion_m)
    steps_lat = min(80, int(np.ceil(lat_dist_m / step_m)))
    steps_lon = min(80, int(np.ceil(lon_dist_m / step_m)))
    
    # Create the coordinate matrix over Pasto area
    grid_lat = np.linspace(lat_min, lat_max, steps_lat)
    grid_lon = np.linspace(lon_min, lon_max, steps_lon)
    
    lat_mid = (lat_min + lat_max) / 2.0
    meters_per_lat = 111111.0
    meters_per_lon = 111111.0 * np.cos(np.radians(lat_mid))
    
    grid_points = []
    
    # Initialize a premium, non-blocking Streamlit progress bar for calculations feedback
    progress_bar = st.progress(0, text="Progreso del cálculo: 0%")
    total_steps = len(grid_lat)
    
    # Calculate coverage and overlaps for each pixel
    for i, lt in enumerate(grid_lat):
        percent_complete = int((i / total_steps) * 100)
        progress_bar.progress(percent_complete, text=f"Calculando cobertura electromagnética: {percent_complete}% (Fila {i+1} de {total_steps})")
        for ln in grid_lon:
            best_rsrp = -150.0
            best_sector_idx = -1
            best_station_lat, best_station_lon = 0.0, 0.0
            all_powers_dbm = []
            
            # Fast geographic pre-filtering: only calculate for stations within 0.015 degrees (~1.6 km)
            # This makes the 55x55 grid compute in less than 0.1s instead of 30 seconds!
            lat_threshold = 0.015
            lon_threshold = 0.015
            
            close_stations = [
                (s_idx, s_lat, s_lon) for s_idx, (s_lat, s_lon) in enumerate(stations_coords_tuple)
                if abs(lt - s_lat) < lat_threshold and abs(ln - s_lon) < lon_threshold
            ]
            
            if not close_stations:
                # Fall back to the absolute closest station
                s_idx, (s_lat, s_lon) = min(
                    enumerate(stations_coords_tuple),
                    key=lambda item: (lt - item[1][0])**2 + (ln - item[1][1])**2
                )
                close_stations = [(s_idx, s_lat, s_lon)]
            
            # Walk through base stations and calculate received powers
            for s_idx, s_lat, s_lon in close_stations:
                dy = (lt - s_lat) * meters_per_lat
                dx = (ln - s_lon) * meters_per_lon
                dist = np.sqrt(dx**2 + dy**2)
                angle = np.degrees(np.arctan2(dx, dy)) % 360
                
                # Check horizontal directivity pattern for Sectors (0 and 180 azimuths)
                for azimuth in [0.0, 180.0]:
                    pat_loss = get_antenna_horizontal_pattern(angle, azimuth)
                    gain_tx = gain_dl_bs + pat_loss
                    
                    env = "los" if dist < 120.0 else "nlos"
                    pl = calculate_itu_p1411_path_loss(dist, freq_ghz, env)
                    pl_total = pl + (total_atmos_loss_db_m * dist) + building_loss
                    
                    rec_pwr = tx_power_dl - feeder_loss + gain_tx + gain_ue + mimo_gain - pl_total
                    rsrp_val = rec_pwr - rsrp_power_ratio_db
                    
                    all_powers_dbm.append((rsrp_val, dist))
                    
                    if rsrp_val > best_rsrp:
                        best_rsrp = rsrp_val
                        best_sector_idx = s_idx
                        best_station_lat = s_lat
                        best_station_lon = s_lon
            
            # Co-channel co-cell Interference calculations
            serving_power_lin = 10 ** (best_rsrp / 10.0)
            interf_pwr_lin = 0.0
            
            for pwr, d in all_powers_dbm:
                lin_p = 10 ** (pwr / 10.0)
                if pwr < best_rsrp:
                    interf_pwr_lin += lin_p
            
            # Apply dynamic ICIC (coordinated scheduling) to reduce co-channel neighbor interference by 15 dB
            interf_pwr_lin = interf_pwr_lin * (10 ** (-15.0 / 10.0))
            total_pwr_lin = serving_power_lin + interf_pwr_lin
            
            # Carrier to Interference ratio (C/I) for co-channel overlap maps
            if interf_pwr_lin > 0.0:
                c_i_val = 10 * np.log10(serving_power_lin / interf_pwr_lin)
            else:
                c_i_val = 30.0  # Ideal isolation
            
            # RSSI
            thermal_noise_lin = 10 ** (thermal_noise_dbm / 10.0)
            rssi_val = 10 * np.log10((total_pwr_lin * total_re) + thermal_noise_lin)
            
            # RSRQ
            rsrq_val = 10 * np.log10(num_rbs * serving_power_lin / (10 ** (rssi_val / 10.0)))
            rsrq_val = max(min(rsrq_val, -3.0), -23.0)
            
            # RS SINR
            noise_re_lin = 10 ** (noise_power_re_dbm / 10.0)
            sinr_val = 10 * np.log10(serving_power_lin / (interf_pwr_lin + noise_re_lin))
            sinr_val = max(min(sinr_val, 30.0), -15.0)
            
            # PDSCH Downlink SINR
            pdsch_sinr = sinr_val + 2.0  # Dynamic ICIC scheduling gain
            
            # PUSCH Uplink SINR calculation
            serving_station_lat, serving_station_lon = stations_coords_tuple[best_sector_idx]
            dy_ul = (lt - serving_station_lat) * meters_per_lat
            dx_ul = (ln - serving_station_lon) * meters_per_lon
            dist_ul = np.sqrt(dx_ul**2 + dy_ul**2)
            env_ul = "los" if dist_ul < 120.0 else "nlos"
            pl_ul = calculate_itu_p1411_path_loss(dist_ul, freq_ghz, env_ul)
            pl_tot_ul = pl_ul + (total_atmos_loss_db_m * dist_ul) + building_loss
            
            rec_pwr_bs = tx_power_ul + gain_ue + gain_ul_bs - feeder_loss + mimo_gain - pl_tot_ul
            rsrp_ul = rec_pwr_bs - rsrp_power_ratio_db
            
            interf_ul_re_dbm = noise_power_re_dbm + 3.0  # Moderate co-channel UL interference
            noise_ul_re_lin = 10 ** (noise_power_re_dbm / 10.0)
            interf_ul_re_lin = 10 ** (interf_ul_re_dbm / 10.0)
            
            pusch_sinr = 10 * np.log10((10 ** (rsrp_ul / 10.0)) / (interf_ul_re_lin + noise_ul_re_lin))
            pusch_sinr = max(min(pusch_sinr, 25.0), -10.0)
            
            # Throughput
            q_m, coding_rate, mod_name = get_mcs_modulation_and_rate(pdsch_sinr)
            th_dl = calculate_real_throughput_mbps(dl_layers, q_m, coding_rate, num_rbs, numerology, dl_sym_ratio, oh_dl)
            
            grid_points.append({
                "lat": lt,
                "lon": ln,
                "rsrp": best_rsrp,
                "rssi": rssi_val,
                "rsrq": rsrq_val,
                "sinr": sinr_val,
                "pdsch_sinr": pdsch_sinr,
                "pusch_sinr": pusch_sinr,
                "throughput": th_dl,
                "c_i": c_i_val,
                "mod_name": mod_name,
                "dist": dist_ul
            })
            
    # Complete and clean up the progress bar once calculations finish
    progress_bar.progress(100, text="Cálculo finalizado: 100%")
    progress_bar.empty()
    
    return grid_points

# =====================================================================
# 7. CRITICAL PRECOMPUTATIONS & ENVELOPE BUDGETS
# =====================================================================
# Gaseous and Rain loss computation
gas_loss_db_km = 0.12  # Standard oxygen/water-vapor absorption at 30GHz
rain_loss_db_km = calculate_rain_attenuation(st.session_state.rain_rate, st.session_state.freq_ghz) * 1000.0
total_atmos_loss_db_m = (gas_loss_db_km + rain_loss_db_km) / 1000.0

# 3GPP Overhead and Symbols structure details
dl_sym_ratio = 8 / 14
ul_sym_ratio = 3 / 14
oh_dl = 0.18
oh_ul = 0.23
rbs_map = {1: 1060, 2: 512, 3: 264}
num_rbs = rbs_map[st.session_state.numerology]
total_re = num_rbs * 12
rsrp_power_ratio_db = 10 * np.log10(total_re)

# MIMO Gains
mimo_gain = 2.2 if st.session_state.mimo_enabled else 0.0
dl_layers = 4 if st.session_state.mimo_enabled else 1
ul_layers = 2 if st.session_state.mimo_enabled else 1

# Link budgets & Maximum Allowed Path Loss (MAPL)
# Thermal noise over channel bandwidth
thermal_noise_dbm = calculate_thermal_noise_power(st.session_state.bw_mhz, st.session_state.noise_figure)
# RSRP sensitivity is defined per Resource Element, not over the entire channel bandwidth.
sens_rsrp_dbm = thermal_noise_dbm - rsrp_power_ratio_db + st.session_state.sinr_min
# Noise power per resource element
noise_power_re_dbm = thermal_noise_dbm - rsrp_power_ratio_db

# Security margins (Shadowing + Body Loss + Interference)
total_margins = st.session_state.shadowing_margin + st.session_state.body_loss + st.session_state.interference_margin

# DL: Tx (Base Station) -> Rx (Terminal UE)
eirp_dl = st.session_state.tx_power_dl - st.session_state.feeder_loss + st.session_state.gain_dl_bs + mimo_gain
gain_ue = 2.0  # standard phone/terminal omnidirectional gain
mapl_dl = eirp_dl + gain_ue - sens_rsrp_dbm - st.session_state.building_loss - total_margins

# UL: Tx (Terminal UE) -> Rx (Base Station)
eirp_ul = st.session_state.tx_power_ul + gain_ue + mimo_gain
mapl_ul = eirp_ul + st.session_state.gain_ul_bs - st.session_state.feeder_loss - sens_rsrp_dbm - st.session_state.building_loss - total_margins

# Solve maximum propagation cell radius based on ITU-R P.1411 and Atmospheric Losses
def solve_itu_radius(mapl_db, env_type):
    low = 1.0
    high = 10000.0
    for _ in range(40):
        mid = (low + high) / 2.0
        pl = calculate_itu_p1411_path_loss(mid, st.session_state.freq_ghz, env_type)
        total_attenuation = pl + (total_atmos_loss_db_m * mid)
        if total_attenuation > mapl_db:
            high = mid
        else:
            low = mid
    return mid

# Max radii calculations
solve_mapl_dl = mapl_dl
solve_mapl_ul = mapl_ul
radius_dl_los = solve_itu_radius(mapl_dl, "los")
radius_ul_los = solve_itu_radius(mapl_ul, "los")
radius_los = min(radius_dl_los, radius_ul_los)

radius_dl_nlos = solve_itu_radius(mapl_dl, "nlos")
radius_ul_nlos = solve_itu_radius(mapl_ul, "nlos")
radius_nlos = min(radius_dl_nlos, radius_ul_nlos)

# Hex Grid layout spacing
if st.session_state.criterio_red == "Línea de Vista (LoS) - Espaciado Abierto":
    r_coverage = radius_los
elif st.session_state.criterio_red == "Sin Línea de Vista (NLoS) - Espaciado Denso":
    r_coverage = radius_nlos
else:
    r_coverage = st.session_state.r_custom

d_site = np.sqrt(3) * r_coverage

# Generate the complete list of calculated towers
all_stations = generate_hex_grid_stations(
    st.session_state.lat_min, st.session_state.lat_max,
    st.session_state.lon_min, st.session_state.lon_max,
    r_coverage
)
total_calculated_stations = len(all_stations)

# No capping to ensure calculations of coverage and overlaps are 100% correct across the full area.
stations_coords = all_stations
stations_limited = False
num_stations = len(stations_coords)

# =====================================================================
# 8. TABS RENDER SYSTEM
# =====================================================================
tabs = st.tabs([
    "📋 Presupuesto de Enlace & Validación UIT-R P.1411", 
    "🗺️ Mapa Georreferenciado & Interferencia", 
    "📈 Análisis Comparativo (MIMO & Numerologías)", 
    "🌌 Visualización 3D y Diagramas de Radiación",
    "💾 Exportación Xirio"
])

# ---------------------------------------------------------------------
# TAB 1: PRESUPUESTO DE ENLACE & VALIDACIÓN UIT-R P.1411
with tabs[0]:
    # Calculate covered area
    lat_mid_calc = (st.session_state.lat_min + st.session_state.lat_max) / 2.0
    meters_per_lat_calc = 111111.0
    meters_per_lon_calc = 111111.0 * np.cos(np.radians(lat_mid_calc))
    width_m_calc = (st.session_state.lon_max - st.session_state.lon_min) * meters_per_lon_calc
    height_m_calc = (st.session_state.lat_max - st.session_state.lat_min) * meters_per_lat_calc
    area_total_km2 = (width_m_calc / 1000.0) * (height_m_calc / 1000.0)
    
    # Premium Outfit Cards
    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
    with col_m1:
        st.markdown(f"""
        <div class="premium-card">
            <div class="premium-value">{total_calculated_stations}</div>
            <div class="premium-title">Celdas Requeridas</div>
            <div class="premium-desc">Estaciones base gNodeB necesarias para cubrir Pasto</div>
        </div>
        """, unsafe_allow_html=True)
    with col_m2:
        st.markdown(f"""
        <div class="premium-card">
            <div class="premium-value">{d_site:.1f} m</div>
            <div class="premium-title">Separación de Antenas</div>
            <div class="premium-desc">Distancia en cuadrícula hexagonal ({d_site/1000.0:.3f} km)</div>
        </div>
        """, unsafe_allow_html=True)
    with col_m3:
        st.markdown(f"""
        <div class="premium-card">
            <div class="premium-value">{area_total_km2:.2f} km²</div>
            <div class="premium-title">Área del Área de Estudio</div>
            <div class="premium-desc">Extensión total delimitada por coordenadas</div>
        </div>
        """, unsafe_allow_html=True)
    with col_m4:
        st.markdown(f"""
        <div class="premium-card">
            <div class="premium-value">{r_coverage:.1f} m</div>
            <div class="premium-title">Radio de Cobertura (Rc)</div>
            <div class="premium-desc">Alcance limitado por presupuesto de enlace (MAPL UL)</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Inform the user if the safety cap was triggered
    if stations_limited:
        st.warning(f"""
        ⚠️ **Aviso de Rendimiento de Interfaz:**  
        Debido a las altas pérdidas configuradas (penetración, lluvia y potencia UL), el radio de celda calculado es muy pequeño ({r_coverage:.1f} m). 
        Para cubrir el área de Pasto se requieren **{total_calculated_stations} estaciones**. Para evitar congelamientos de tu navegador, la interfaz 
        ha acotado la simulación visual a las **{MAX_STATIONS_LIMIT} estaciones céntricas**. Los cálculos del presupuesto de enlace y capacidad general siguen siendo 100% correctos y matemáticamente precisos.
        """)
        
    st.markdown("""
    > [!IMPORTANT]
    > **Validación Científica del Modelo UIT-R P.1411:**  
    > El modelo **UIT-R P.1411** de la Unión Internacional de Telecomunicaciones define ecuaciones *site-general* específicas para la propagación de ondas milimétricas (banda FR2: 29 GHz - 33.4 GHz) a distancias cortas exteriores en entornos urbanos y suburbanos con alturas de antena diferenciadas:
    > 
    > **1. Ecuaciones de Pérdida de Trayectoria (Path Loss):**
    > - **Línea de Vista (LoS):**  
    >   $$PL_{LoS}(d, f) = 10 \\alpha_{LoS} \\log_{10}(d) + \\beta_{LoS} + 10 \\gamma_{LoS} \\log_{10}(f_{GHz}) + A_{atmos}$$
    >   Donde: $\\alpha_{LoS} = 2.12$ (pendiente de distancia), $\\beta_{LoS} = 29.2$ (pérdidas de referencia), $\\gamma_{LoS} = 2.11$ (coeficiente de frecuencia).
    > - **Sin Línea de Vista (NLoS):**  
    >   $$PL_{NLoS}(d, f) = 10 \\alpha_{NLoS} \\log_{10}(d) + \\beta_{NLoS} + 10 \\gamma_{NLoS} \\log_{10}(f_{GHz}) + A_{atmos} + L_{penetration}$$
    >   Donde: $\\alpha_{NLoS} = 4.00$, $\\beta_{NLoS} = 10.2$, $\\gamma_{NLoS} = 2.30$ y $L_{penetration}$ es la pérdida por penetración en edificios ($20$ dB por defecto).
    > 
    > **2. Corrección por Altura y Condiciones Físicas:**
    > - **Altura de Transmisor (gNodeB):** $25$ metros (sobre el terreno para optimizar la línea de vista sobre obstáculos típicos).
    > - **Altura de Receptor (Terminal UE):** $1.5$ metros (altura promedio de operación móvil en exteriores).
    > - **Atenuación Atmosférica ($A_{atmos}$):** Suma del desvanecimiento gaseoso por oxígeno/vapor ($0.12$ dB/km) y la **atenuación por lluvia de Pasto** estimada mediante el estándar **UIT-R P.838**:
    >   $$A_{lluvia} = k \\cdot R^\\alpha \\approx 0.224 \\cdot R^{1.012} \\quad \\text{[dB/km]}$$
    """)
    
    col1, col2 = st.columns(2)
    with col1:
        st.write("### ⚙️ Parámetros Principales Obligatorios del Sistema")
        params_data = {
            "Parámetro Requerido": [
                "Tipo de Sistema", "Banda de Frecuencia", "Ancho de Banda de Canal", 
                "Altura Antenas Transmisor (BS)", "Altura Antenas Terminal (UE)",
                "Ganancia Antena DL gNodeB", "Ganancia Antena UL gNodeB", 
                "Pérdidas de Alimentador", "Planificador de Recursos", 
                "Configuración TDD", "Periodicidad DL-UL", "Modo de Implementación",
                "Potencia DL gNodeB / UL UE", "PRACH Preamble", "ICIC", "Carga de Tráfico",
                "Sensibilidad RSRP del Terminal"
            ],
            "Valor Configurado": [
                "Estándar 5G NR", f"{st.session_state.freq_ghz} GHz (Banda 29 - 33.4 GHz)", f"{st.session_state.bw_mhz} MHz",
                "25 metros", "1.5 metros",
                "18 dBi (Vertical Beamforming)", "2 dBi (Vertical Beamforming)",
                "2 dB", "Proporcional y Justo (Proportional Fair)",
                "Activa (8 símbolos DL, 3 símbolos UL)", "0.5 ms", "No Independiente (NSA)",
                f"{st.session_state.tx_power_dl} dBm / {st.session_state.tx_power_ul} dBm", "Categoría Corto", "Dinámico (Dynamic ICIC)", "95%",
                f"{sens_rsrp_dbm:.1f} dBm"
            ]
        }
        st.table(pd.DataFrame(params_data))
        
    with col2:
        st.write("### 🧮 Tabla Comparativa del Presupuesto de Enlace (Link Budget)")
        budget_data = {
            "Parámetro de Enlace": [
                "EIRP (Potencia Radiada Efectiva)",
                "Pérdidas por Cableado/Feeder",
                "Pérdida de Penetración en Edificios",
                "Ruido Térmico de Canal",
                "Sensibilidad del Terminal RSRP",
                "Pérdida Máxima de Trayecto (MAPL)",
                "Atenuación Lluvia + Gases Atmosféricos",
                "Alcance Máximo Calculado (LoS)",
                "Alcance Máximo Calculado (NLoS)"
            ],
            "Enlace Descendente (Downlink - DL)": [
                f"{eirp_dl:.2f} dBm",
                f"{st.session_state.feeder_loss} dB",
                f"{st.session_state.building_loss} dB",
                f"{thermal_noise_dbm:.2f} dBm",
                f"{sens_rsrp_dbm:.2f} dBm",
                f"{mapl_dl:.2f} dB",
                f"{rain_loss_db_km + gas_loss_db_km:.3f} dB/km",
                f"{radius_dl_los:.1f} metros",
                f"{radius_dl_nlos:.1f} metros"
            ],
            "Enlace Ascendente (Uplink - UL)": [
                f"{eirp_ul:.2f} dBm",
                "0.0 dB (Directo)",
                f"{st.session_state.building_loss} dB",
                f"{thermal_noise_dbm:.2f} dBm",
                f"{sens_rsrp_dbm:.2f} dBm",
                f"{mapl_ul:.2f} dB",
                f"{rain_loss_db_km + gas_loss_db_km:.3f} dB/km",
                f"{radius_ul_los:.1f} metros",
                f"{radius_ul_nlos:.1f} metros"
            ]
        }
        st.table(pd.DataFrame(budget_data))

# ---------------------------------------------------------------------
# TAB 2: MAPA GEORREFERENCIADO & INTERFERENCIA
# ---------------------------------------------------------------------
with tabs[1]:
    st.subheader("🗺️ Cuadrícula de Estaciones y Mapas de Cobertura Georreferenciados")
    
    # Define geographical center of the study area
    lat_mid = (st.session_state.lat_min + st.session_state.lat_max) / 2.0
    lon_mid = (st.session_state.lon_min + st.session_state.lon_max) / 2.0
    
    # Inform the user if the safety cap was triggered
    if stations_limited:
        st.info(f"💡 El mapa muestra las {MAX_STATIONS_LIMIT} estaciones representativas para mantener la fluidez de renderizado del navegador.")
        
    st.markdown("""
    Esta sección visualiza de forma interactiva la red de estaciones en Pasto. Puedes seleccionar cualquiera de los **8 mapas disponibles** 
    para analizar la sectorización de 180° y las diferentes métricas de calidad de radio electromagnéticas.
    """)
    
    # 8 maps selector dropdown
    selected_map = st.selectbox(
        "🗺️ Selecciona el Mapa a Visualizar",
        [
            "1. Mapa de Estaciones y Sectores Base (180°)",
            "2. Mapa de Interferencias Co-canal (Zonas Overlap)",
            "3. Mapa de Cobertura RSSI (dBm)",
            "4. Mapa de Cobertura RSRP (dBm)",
            "5. Mapa de Cobertura RSRQ (dB)",
            "6. Mapa de Cobertura RS SINR (dB)",
            "7. Mapa de Cobertura PDSCH SINR (dB)",
            "8. Mapa de Cobertura PUSCH SINR (dB)"
        ]
    )
    
    # High-performance cached grid retrieval wrapped in a loading spinner
    with st.spinner("Calculando mapas de cobertura y acoplamientos co-canal con modelo UIT-R P.1411..."):
        stations_tuple = tuple(stations_coords)
        
        # Initialize manual cache in session state if not present
        if "grid_cache" not in st.session_state:
            st.session_state.grid_cache = {}
            
        cache_key = (
            st.session_state.lat_min, st.session_state.lat_max,
            st.session_state.lon_min, st.session_state.lon_max,
            stations_tuple, st.session_state.freq_ghz, st.session_state.bw_mhz,
            st.session_state.tx_power_dl, st.session_state.tx_power_ul,
            st.session_state.gain_dl_bs, st.session_state.gain_ul_bs,
            st.session_state.feeder_loss, st.session_state.noise_figure,
            st.session_state.sinr_min, st.session_state.mimo_enabled,
            st.session_state.rain_rate, st.session_state.building_loss,
            st.session_state.numerology
        )
        
        if cache_key in st.session_state.grid_cache:
            grid_data = st.session_state.grid_cache[cache_key]
        else:
            # Bounded memory cache to prevent leaking state
            if len(st.session_state.grid_cache) > 5:
                st.session_state.grid_cache.clear()
                
            grid_data = get_cached_grid_points(
                st.session_state.lat_min, st.session_state.lat_max,
                st.session_state.lon_min, st.session_state.lon_max,
                stations_tuple, st.session_state.freq_ghz, st.session_state.bw_mhz,
                st.session_state.tx_power_dl, st.session_state.tx_power_ul,
                st.session_state.gain_dl_bs, st.session_state.gain_ul_bs,
                st.session_state.feeder_loss, st.session_state.noise_figure,
                st.session_state.sinr_min, st.session_state.mimo_enabled,
                st.session_state.rain_rate, st.session_state.building_loss,
                st.session_state.numerology
            )
            st.session_state.grid_cache[cache_key] = grid_data
            
        df_grid = pd.DataFrame(grid_data)
        
    # Set map configuration based on selection
    if "1. Mapa de Estaciones" in selected_map:
        mode = "sectors"
        metric_title = "Mapa de Estaciones y Sectores Base"
    elif "2. Mapa de Interferencias" in selected_map:
        mode = "interference"
        metric_title = "Mapa de Relación C/I Co-canal (Overlaps)"
        val_col = "c_i"
        unit = "dB"
        colors_scale = ["#ef4444", "#f59e0b", "#10b981", "#3b82f6"]
        thresholds = [3.0, 10.0, 20.0]
    elif "3. Mapa de Cobertura RSSI" in selected_map:
        mode = "metric"
        metric_title = "Mapa de Cobertura RSSI"
        val_col = "rssi"
        unit = "dBm"
        colors_scale = ["#ef4444", "#f59e0b", "#10b981", "#3b82f6"]
        thresholds = [-90.0, -80.0, -70.0]
    elif "4. Mapa de Cobertura RSRP" in selected_map:
        mode = "metric"
        metric_title = "Mapa de Cobertura RSRP"
        val_col = "rsrp"
        unit = "dBm"
        colors_scale = ["#ef4444", "#f59e0b", "#10b981", "#3b82f6"]
        thresholds = [-110.0, -95.0, -80.0]
    elif "5. Mapa de Cobertura RSRQ" in selected_map:
        mode = "metric"
        metric_title = "Mapa de Cobertura RSRQ"
        val_col = "rsrq"
        unit = "dB"
        colors_scale = ["#ef4444", "#f59e0b", "#10b981", "#3b82f6"]
        thresholds = [-18.5, -14.0, -9.0]
    elif "6. Mapa de Cobertura RS SINR" in selected_map:
        mode = "metric"
        metric_title = "Mapa de Cobertura RS SINR"
        val_col = "sinr"
        unit = "dB"
        colors_scale = ["#ef4444", "#f59e0b", "#10b981", "#3b82f6"]
        thresholds = [0.0, 7.5, 15.0]
    elif "7. Mapa de Cobertura PDSCH SINR" in selected_map:
        mode = "metric"
        metric_title = "Mapa de Cobertura PDSCH SINR (Descendente)"
        val_col = "pdsch_sinr"
        unit = "dB"
        colors_scale = ["#ef4444", "#f59e0b", "#10b981", "#3b82f6"]
        thresholds = [0.0, 7.5, 18.0]
    else:
        mode = "metric"
        metric_title = "Mapa de Cobertura PUSCH SINR (Ascendente)"
        val_col = "pusch_sinr"
        unit = "dB"
        colors_scale = ["#ef4444", "#f59e0b", "#10b981", "#3b82f6"]
        thresholds = [-3.0, 5.0, 15.0]

    # High-speed Leaflet Canvas Map rendering
    st_leaflet(
        lat_mid=lat_mid, lon_mid=lon_mid,
        lat_min=st.session_state.lat_min, lon_min=st.session_state.lon_min,
        lat_max=st.session_state.lat_max, lon_max=st.session_state.lon_max,
        stations_coords=stations_coords, r_coverage=r_coverage, mode=mode,
        grid_data=grid_data, val_col=val_col if mode != "sectors" else "rsrp", unit=unit if mode != "sectors" else "dBm",
        thresholds=thresholds if mode != "sectors" else [-110.0, -95.0, -80.0],
        colors_scale=colors_scale if mode != "sectors" else ["#ef4444", "#f59e0b", "#10b981", "#3b82f6"],
        metric_title=metric_title
    )
    
    # Legend panel
    if mode == "sectors":
        st.markdown(f"""
        <div style="background-color: #1f2937; padding: 16px; border-radius: 12px; border: 1px solid rgba(59, 130, 246, 0.2); margin-top: 15px;">
            <h4 style="margin: 0 0 10px 0; color: #ecf0f1; font-size: 1.05rem;">🟢 Leyenda del Mapa (Sectores Activos 180° - Pasto)</h4>
            <div style="display: flex; gap: 20px; flex-wrap: wrap;">
                <div style="display: flex; align-items: center; gap: 8px;">
                    <span style="display: inline-block; width: 14px; height: 14px; background-color: #10b981; border-radius: 50%;"></span>
                    <span style="color: #f3f4f6; font-size: 0.9rem;"><strong>Sector 1 (Norte):</strong> Cobertura Azimut 0°</span>
                </div>
                <div style="display: flex; align-items: center; gap: 8px;">
                    <span style="display: inline-block; width: 14px; height: 14px; background-color: #3b82f6; border-radius: 50%;"></span>
                    <span style="color: #f3f4f6; font-size: 0.9rem;"><strong>Sector 2 (Sur):</strong> Cobertura Azimut 180°</span>
                </div>
                <div style="display: flex; align-items: center; gap: 8px;">
                    <span style="display: inline-block; width: 10px; height: 10px; background-color: #3b82f6; border: 2px solid #1e3a8a; border-radius: 50%;"></span>
                    <span style="color: #f3f4f6; font-size: 0.9rem;"><strong>Marcadores Azules:</strong> Estaciones Base gNodeB (25m)</span>
                </div>
            </div>
            <div style="margin-top: 10px; font-size: 0.8rem; color: #9ca3af;">
                * La red completa de {total_calculated_stations} celdas hexagonales ha sido trazada con una separación entre antenas de {d_site:.1f} metros.
            </div>
        </div>
        """, unsafe_allow_html=True)
    elif mode == "interference":
        st.markdown(f"""
        <div style="background-color: #1f2937; padding: 16px; border-radius: 12px; border: 1px solid rgba(59, 130, 246, 0.2); margin-top: 15px;">
            <h4 style="margin: 0 0 10px 0; color: #ecf0f1; font-size: 1.05rem;">⚠️ Leyenda de Interferencias Co-canal / Relación C/I (Overlaps)</h4>
            <div style="display: flex; gap: 20px; flex-wrap: wrap;">
                <div style="display: flex; align-items: center; gap: 8px;">
                    <span style="display: inline-block; width: 18px; height: 18px; background-color: #3b82f6; border-radius: 4px; opacity: 0.5;"></span>
                    <span style="color: #f3f4f6; font-size: 0.9rem;"><strong>Excelente:</strong> C/I &ge; 20 dB (Aislamiento óptimo)</span>
                </div>
                <div style="display: flex; align-items: center; gap: 8px;">
                    <span style="display: inline-block; width: 18px; height: 18px; background-color: #10b981; border-radius: 4px; opacity: 0.5;"></span>
                    <span style="color: #f3f4f6; font-size: 0.9rem;"><strong>Bueno:</strong> 10 a 20 dB (Bajo solapamiento)</span>
                </div>
                <div style="display: flex; align-items: center; gap: 8px;">
                    <span style="display: inline-block; width: 18px; height: 18px; background-color: #f59e0b; border-radius: 4px; opacity: 0.5;"></span>
                    <span style="color: #f3f4f6; font-size: 0.9rem;"><strong>Regular:</strong> 3 a 10 dB (Interferencia moderada)</span>
                </div>
                <div style="display: flex; align-items: center; gap: 8px;">
                    <span style="display: inline-block; width: 18px; height: 18px; background-color: #ef4444; border-radius: 4px; opacity: 0.5;"></span>
                    <span style="color: #f3f4f6; font-size: 0.9rem;"><strong>Crítico:</strong> &lt; 3 dB (Solapamiento severo)</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div style="background-color: #1f2937; padding: 16px; border-radius: 12px; border: 1px solid rgba(59, 130, 246, 0.2); margin-top: 15px;">
            <h4 style="margin: 0 0 10px 0; color: #ecf0f1; font-size: 1.05rem;">📊 Leyenda de Mapeo de Cobertura: {metric_title}</h4>
            <div style="display: flex; gap: 20px; flex-wrap: wrap;">
                <div style="display: flex; align-items: center; gap: 8px;">
                    <span style="display: inline-block; width: 18px; height: 18px; background-color: #3b82f6; border-radius: 4px; opacity: 0.5;"></span>
                    <span style="color: #f3f4f6; font-size: 0.9rem;"><strong>Excelente:</strong> &ge; {thresholds[2]} {unit}</span>
                </div>
                <div style="display: flex; align-items: center; gap: 8px;">
                    <span style="display: inline-block; width: 18px; height: 18px; background-color: #10b981; border-radius: 4px; opacity: 0.5;"></span>
                    <span style="color: #f3f4f6; font-size: 0.9rem;"><strong>Bueno:</strong> {thresholds[1]} a {thresholds[2]} {unit}</span>
                </div>
                <div style="display: flex; align-items: center; gap: 8px;">
                    <span style="display: inline-block; width: 18px; height: 18px; background-color: #f59e0b; border-radius: 4px; opacity: 0.5;"></span>
                    <span style="color: #f3f4f6; font-size: 0.9rem;"><strong>Regular:</strong> {thresholds[0]} a {thresholds[1]} {unit}</span>
                </div>
                <div style="display: flex; align-items: center; gap: 8px;">
                    <span style="display: inline-block; width: 18px; height: 18px; background-color: #ef4444; border-radius: 4px; opacity: 0.5;"></span>
                    <span style="color: #f3f4f6; font-size: 0.9rem;"><strong>Deficiente / Sin Cobertura:</strong> &lt; {thresholds[0]} {unit}</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
    # ECharts statistics rendering (Only for Maps 2 to 8)
    if mode != "sectors":
        st.markdown("---")
        st.subheader(f"📈 Análisis Estadístico de {metric_title}")
        col1, col2 = st.columns(2)
        with col1:
            df_sorted = df_grid.sort_values(by="dist").iloc[::2]
            chart_line_options = {
                "title": {
                    "text": f"Variación de {metric_title.split(' ')[2]} vs Distancia",
                    "textStyle": {"color": "#ecf0f1", "fontSize": 14}
                },
                "tooltip": {"trigger": "axis"},
                "xAxis": {
                    "type": "value",
                    "name": "Distancia (m)",
                    "nameTextStyle": {"color": "#9ca3af"},
                    "axisLabel": {"color": "#9ca3af"},
                    "splitLine": {"lineStyle": {"color": "#374151"}}
                },
                "yAxis": {
                    "type": "value",
                    "name": unit,
                    "nameTextStyle": {"color": "#9ca3af"},
                    "axisLabel": {"color": "#9ca3af"},
                    "splitLine": {"lineStyle": {"color": "#374151"}}
                },
                "series": [{
                    "data": [[float(row["dist"]), float(row[val_col])] for _, row in df_sorted.iterrows()],
                    "type": "line",
                    "smooth": True,
                    "showSymbol": False,
                    "lineStyle": {"color": "#3b82f6", "width": 3},
                    "areaStyle": {
                        "color": {
                            "type": "linear",
                            "x": 0, "y": 0, "x2": 0, "y2": 1,
                            "colorStops": [
                                {"offset": 0, "color": "rgba(59, 130, 246, 0.4)"},
                                {"offset": 1, "color": "rgba(59, 130, 246, 0.0)"}
                            ]
                        }
                    }
                }]
            }
            st_echarts_gl(options=chart_line_options, height="320px", key="metric_dist_chart_app_cached")
            
        with col2:
            poor_cnt = int(np.sum(df_grid[val_col] < thresholds[0]))
            reg_cnt = int(np.sum((df_grid[val_col] >= thresholds[0]) & (df_grid[val_col] < thresholds[1])))
            good_cnt = int(np.sum((df_grid[val_col] >= thresholds[1]) & (df_grid[val_col] < thresholds[2])))
            exc_cnt = int(np.sum(df_grid[val_col] >= thresholds[2]))
            total_p = len(df_grid)
            
            chart_bar_options = {
                "title": {
                    "text": "Distribución Porcentual del Área de Cobertura",
                    "textStyle": {"color": "#ecf0f1", "fontSize": 14}
                },
                "tooltip": {"trigger": "axis", "formatter": "{b}: {c}%"},
                "xAxis": {
                    "type": "category",
                    "data": ["Deficiente", "Regular", "Buena", "Excelente"],
                    "axisLabel": {"color": "#ecf0f1"}
                },
                "yAxis": {
                    "type": "value",
                    "name": "% Área",
                    "nameTextStyle": {"color": "#9ca3af"},
                    "axisLabel": {"color": "#9ca3af"},
                    "splitLine": {"lineStyle": {"color": "#374151"}}
                },
                "series": [{
                    "type": "bar",
                    "data": [
                        {"value": round((poor_cnt / total_p)*100, 1), "itemStyle": {"color": "#ef4444"}},
                        {"value": round((reg_cnt / total_p)*100, 1), "itemStyle": {"color": "#f59e0b"}},
                        {"value": round((good_cnt / total_p)*100, 1), "itemStyle": {"color": "#10b981"}},
                        {"value": round((exc_cnt / total_p)*100, 1), "itemStyle": {"color": "#2563eb"}}
                    ],
                    "label": {
                        "show": True,
                        "position": "top",
                        "color": "#ecf0f1",
                        "formatter": "{c}%"
                    }
                }]
            }
            st_echarts_gl(options=chart_bar_options, height="320px", key="distribution_bar_chart_app_cached")
            
        # Second row of metrics: CDF and Distance Bins Average
        st.markdown("##### ⚙️ Métricas Avanzadas de Ingeniería de Cobertura")
        col3, col4 = st.columns(2)
        with col3:
            # 1. Calculate CDF (Cumulative Distribution Function)
            sorted_vals = np.sort(df_grid[val_col].values)
            n_vals = len(sorted_vals)
            step_cdf = max(1, n_vals // 50)
            cdf_vals = sorted_vals[::step_cdf]
            cdf_pcts = [round(((idx * step_cdf + 1) / n_vals) * 100, 1) for idx in range(len(cdf_vals))]
            
            chart_cdf_options = {
                "title": {
                    "text": f"Distribución Acumulada (CDF) de {metric_title.split(' ')[2]}",
                    "textStyle": {"color": "#ecf0f1", "fontSize": 14}
                },
                "tooltip": {
                    "trigger": "axis",
                    "formatter": "Señal: {b} " + unit + "<br>Probabilidad Cobertura: {c}%"
                },
                "xAxis": {
                    "type": "category",
                    "data": [f"{float(v):.1f}" for v in cdf_vals],
                    "axisLabel": {"color": "#9ca3af", "rotate": 45},
                    "name": unit,
                    "nameTextStyle": {"color": "#9ca3af"}
                },
                "yAxis": {
                    "type": "value",
                    "name": "% Probabilidad",
                    "nameTextStyle": {"color": "#9ca3af"},
                    "axisLabel": {"color": "#9ca3af"},
                    "splitLine": {"lineStyle": {"color": "#374151"}},
                    "max": 100
                },
                "series": [{
                    "data": cdf_pcts,
                    "type": "line",
                    "smooth": True,
                    "showSymbol": False,
                    "lineStyle": {"color": "#10b981", "width": 3},
                    "areaStyle": {
                        "color": {
                            "type": "linear",
                            "x": 0, "y": 0, "x2": 0, "y2": 1,
                            "colorStops": [
                                {"offset": 0, "color": "rgba(16, 185, 129, 0.4)"},
                                {"offset": 1, "color": "rgba(16, 185, 129, 0.0)"}
                            ]
                        }
                    }
                }]
            }
            st_echarts_gl(options=chart_cdf_options, height="320px", key="cdf_line_chart_app_cached")
            
        with col4:
            # 2. Calculate average signal by distance bins
            bins = [0.0, 40.0, 80.0, 120.0, 160.0, 10000.0]
            bin_labels = ["0-40m", "40-80m", "80-120m", "120-160m", ">160m"]
            bin_means = []
            for b_idx in range(len(bins)-1):
                sub_df = df_grid[(df_grid["dist"] >= bins[b_idx]) & (df_grid["dist"] < bins[b_idx+1])]
                if not sub_df.empty:
                    bin_means.append(round(float(sub_df[val_col].mean()), 1))
                else:
                    bin_means.append(0.0)
            
            chart_bin_options = {
                "title": {
                    "text": "Nivel de Señal Promedio por Intervalos de Distancia",
                    "textStyle": {"color": "#ecf0f1", "fontSize": 14}
                },
                "tooltip": {"trigger": "axis", "formatter": "{b}: {c} " + unit},
                "xAxis": {
                    "type": "category",
                    "data": bin_labels,
                    "axisLabel": {"color": "#ecf0f1"}
                },
                "yAxis": {
                    "type": "value",
                    "name": unit,
                    "nameTextStyle": {"color": "#9ca3af"},
                    "axisLabel": {"color": "#9ca3af"},
                    "splitLine": {"lineStyle": {"color": "#374151"}}
                },
                "series": [{
                    "type": "bar",
                    "data": [
                        {"value": bin_means[0], "itemStyle": {"color": "#3b82f6"}},
                        {"value": bin_means[1], "itemStyle": {"color": "#60a5fa"}},
                        {"value": bin_means[2], "itemStyle": {"color": "#10b981"}},
                        {"value": bin_means[3], "itemStyle": {"color": "#f59e0b"}},
                        {"value": bin_means[4], "itemStyle": {"color": "#ef4444"}}
                    ],
                    "label": {
                        "show": True,
                        "position": "top",
                        "color": "#ecf0f1"
                    }
                }]
            }
            st_echarts_gl(options=chart_bin_options, height="320px", key="distance_bins_bar_chart_app_cached")

# ---------------------------------------------------------------------
# TAB 3: ANÁLISIS COMPARATIVO (MIMO & NUMEROLOGÍAS CRUZADAS)
# ---------------------------------------------------------------------
with tabs[2]:
    st.subheader("📈 Análisis Comparativo y Escalabilidad de Numerologías Cruzadas con MIMO")
    st.markdown("""
    En esta sección se evalúan las **Numerologías 1 (30 kHz)**, **2 (60 kHz)** y **3 (120 kHz)** en dos condiciones: **MIMO Activado** (DL 64x4, UL 2x4) y **MIMO Desactivado** (1x1).
    """)
    
    # Cross-numerology calculations
    comparative_results = []
    
    for mu in [1, 2, 3]:
        scs = 15 * (2 ** mu)
        slot_dur = 1.0 / (2 ** (mu - 1))
        sym_dur = 66.67 / (2 ** (mu - 1))
        rbs = rbs_map[mu]
        
        # Scenario 1: MIMO ON
        m_gain_on = 2.2
        l_dl_on = 4
        l_ul_on = 2
        
        mapl_dl_on = eirp_dl + gain_ue - sens_rsrp_dbm - st.session_state.building_loss
        mapl_ul_on = eirp_ul + st.session_state.gain_ul_bs - st.session_state.feeder_loss - sens_rsrp_dbm - st.session_state.building_loss
        radius_los_on = min(solve_itu_radius(mapl_dl_on, "los"), solve_itu_radius(mapl_ul_on, "los"))
        radius_nlos_on = min(solve_itu_radius(mapl_dl_on, "nlos"), solve_itu_radius(mapl_ul_on, "nlos"))
        
        th_dl_on = calculate_real_throughput_mbps(l_dl_on, 8, 0.925, rbs, mu, dl_sym_ratio, oh_dl)
        th_ul_on = calculate_real_throughput_mbps(l_ul_on, 6, 0.925, rbs, mu, ul_sym_ratio, oh_ul)
        
        # Scenario 2: MIMO OFF
        l_dl_off = 1
        l_ul_off = 1
        
        mapl_dl_off = mapl_dl_on - 2.2
        mapl_ul_off = mapl_ul_on - 2.2
        radius_los_off = min(solve_itu_radius(mapl_dl_off, "los"), solve_itu_radius(mapl_ul_off, "los"))
        radius_nlos_off = min(solve_itu_radius(mapl_dl_off, "nlos"), solve_itu_radius(mapl_ul_off, "nlos"))
        
        th_dl_off = calculate_real_throughput_mbps(l_dl_off, 8, 0.925, rbs, mu, dl_sym_ratio, oh_dl)
        th_ul_off = calculate_real_throughput_mbps(l_ul_off, 6, 0.925, rbs, mu, ul_sym_ratio, oh_ul)
        
        comparative_results.append({
            "Numerología": f"μ = {mu} (SCS {scs} kHz)",
            "MIMO": "Activado",
            "Alcance LoS (m)": f"{radius_los_on:.1f} m",
            "Alcance NLoS (m)": f"{radius_nlos_on:.1f} m",
            "Throughput DL Peak": f"{th_dl_on/1000:.3f} Gbps",
            "Throughput UL Peak": f"{th_ul_on:.1f} Mbps",
            "Duración Slot / Símbolo": f"{slot_dur:.3f} ms / {sym_dur:.2f} μs",
            "RBs Activos": rbs
        })
        comparative_results.append({
            "Numerología": f"μ = {mu} (SCS {scs} kHz)",
            "MIMO": "Desactivado",
            "Alcance LoS (m)": f"{radius_los_off:.1f} m",
            "Alcance NLoS (m)": f"{radius_nlos_off:.1f} m",
            "Throughput DL Peak": f"{th_dl_off/1000:.3f} Gbps",
            "Throughput UL Peak": f"{th_ul_off:.1f} Mbps",
            "Duración Slot / Símbolo": f"{slot_dur:.3f} ms / {sym_dur:.2f} μs",
            "RBs Activos": rbs
        })
        
    df_comp = pd.DataFrame(comparative_results)
    st.table(df_comp)
    
    st.markdown("""
    > [!NOTE]
    > **Explicación de Escalabilidad y Estructura Física:**
    > - **Numerología 1 (SCS = 30 kHz):** Ideal para coberturas más amplias con mayor duración de slot ($0.5$ ms). Ofrece mayor tolerancia a la dispersión de retardo, pero la latencia de capa física es mayor.
    > - **Numerología 2 (SCS = 60 kHz):** Configuración equilibrada con slot de $0.25$ ms.
    > - **Numerología 3 (SCS = 120 kHz):** Estructura nativa idónea para mmWave. Cuenta con slots ultra-cortos ($0.125$ ms) y duración de símbolo de apenas $8.33$ μs, lo cual reduce drásticamente el RTT físico y habilita servicios en tiempo real de ultra-baja latencia (URLLC).
    > - **Efecto de MIMO:** La activación de MIMO (64x4 DL) aporta **2.2 dB de ganancia** incrementando la cobertura en aproximadamente **18%**, y multiplica por **4 la velocidad pico de descarga** debido a la multiplexación espacial de 4 flujos paralelos.
    """)
    
    st.write("### 📊 Gráficos Comparativos de Capacidad y Alcance")
    
    col1, col2 = st.columns(2)
    with col1:
        # Downlink comparison chart
        chart_comp_dl = {
            "title": {"text": "Comparativa de Throughput Descendente (Gbps)", "textStyle": {"color": "#ecf0f1", "fontSize": 14}},
            "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
            "legend": {"data": ["MIMO Activo", "MIMO Inactivo"], "textStyle": {"color": "#ecf0f1"}},
            "xAxis": {"type": "category", "data": ["SCS 30 kHz (μ=1)", "SCS 60 kHz (μ=2)", "SCS 120 kHz (μ=3)"], "axisLabel": {"color": "#ecf0f1"}},
            "yAxis": {"type": "value", "name": "Gbps", "axisLabel": {"color": "#9ca3af"}, "splitLine": {"lineStyle": {"color": "#374151"}}},
            "series": [
                {
                    "name": "MIMO Activo",
                    "type": "bar",
                    "data": [
                        round(calculate_real_throughput_mbps(4, 8, 0.925, rbs_map[1], 1, dl_sym_ratio, oh_dl)/1000.0, 2),
                        round(calculate_real_throughput_mbps(4, 8, 0.925, rbs_map[2], 2, dl_sym_ratio, oh_dl)/1000.0, 2),
                        round(calculate_real_throughput_mbps(4, 8, 0.925, rbs_map[3], 3, dl_sym_ratio, oh_dl)/1000.0, 2)
                    ],
                    "itemStyle": {"color": "#2563eb"}
                },
                {
                    "name": "MIMO Inactivo",
                    "type": "bar",
                    "data": [
                        round(calculate_real_throughput_mbps(1, 8, 0.925, rbs_map[1], 1, dl_sym_ratio, oh_dl)/1000.0, 2),
                        round(calculate_real_throughput_mbps(1, 8, 0.925, rbs_map[2], 2, dl_sym_ratio, oh_dl)/1000.0, 2),
                        round(calculate_real_throughput_mbps(1, 8, 0.925, rbs_map[3], 3, dl_sym_ratio, oh_dl)/1000.0, 2)
                    ],
                    "itemStyle": {"color": "#ef4444"}
                }
            ]
        }
        st_echarts_gl(options=chart_comp_dl, height="320px", key="echarts_comp_dl")
        
    with col2:
        # Coverage comparison chart
        chart_comp_rad = {
            "title": {"text": "Comparativa de Alcance Celular LoS (m)", "textStyle": {"color": "#ecf0f1", "fontSize": 14}},
            "tooltip": {"trigger": "axis", "axisPointer": {"type": "shadow"}},
            "legend": {"data": ["MIMO Activo", "MIMO Inactivo"], "textStyle": {"color": "#ecf0f1"}},
            "xAxis": {"type": "category", "data": ["SCS 30 kHz (μ=1)", "SCS 60 kHz (μ=2)", "SCS 120 kHz (μ=3)"], "axisLabel": {"color": "#ecf0f1"}},
            "yAxis": {"type": "value", "name": "metros", "axisLabel": {"color": "#9ca3af"}, "splitLine": {"lineStyle": {"color": "#374151"}}},
            "series": [
                {
                    "name": "MIMO Activo",
                    "type": "bar",
                    "data": [round(radius_los, 1), round(radius_los, 1), round(radius_los, 1)],
                    "itemStyle": {"color": "#10b981"}
                },
                {
                    "name": "MIMO Inactivo",
                    "type": "bar",
                    "data": [round(radius_los_off, 1), round(radius_los_off, 1), round(radius_los_off, 1)],
                    "itemStyle": {"color": "#f59e0b"}
                }
            ]
        }
        st_echarts_gl(options=chart_comp_rad, height="320px", key="echarts_comp_rad")

# ---------------------------------------------------------------------
# TAB 4: VISUALIZACIÓN 3D Y DIAGRAMAS DE RADIACIÓN
# ---------------------------------------------------------------------
with tabs[3]:
    st.subheader("🌌 Visualización 3D y Modelado Electromagnético")
    st.markdown("""
    Generación tridimensional interactiva. Selecciona una estación base para modelar su
    **Diagrama de Radiación 3D** paramétrico de sectores directivos en alta resolución (usando **Apache ECharts-GL**)
    y simular la propagación espacial del frente de onda electromagnético.
    """)
    
    antenna_options = [f"gNodeB_Pasto_{i+1:03d}" for i in range(num_stations)]
    selected_ant = st.selectbox("🎯 Selecciona la Estación Base a Simular en 3D", antenna_options)
    
    ant_idx = antenna_options.index(selected_ant)
    ant_lat, ant_lon = stations_coords[ant_idx]
    
    st.markdown(f"**Coordenadas Geográficas de {selected_ant}:** Latitud `{ant_lat:.5f}°`, Longitud `{ant_lon:.5f}°` | **Altura:** `{st.session_state.antenna_height:.1f} metros sobre el suelo`")

    st.markdown("---")
    st.subheader("🗼 Modelado Estructural 3D: Estación Base gNodeB y Módulo MIMO")
    st.markdown(f"""
    Simulación tridimensional interactiva de la estructura física del sitio (**mástil monopolo de {st.session_state.antenna_height:.1f} metros de altura**) 
    y la disposición de los paneles de antena dual-sector contrapuestos (Norte a 0° y Sur a 180°).
    
    Observe cómo la configuración física se re-adapta de forma dinámica según el menú lateral:
    - **Con MIMO Activo**: Los chasis sectoriales cargan la matriz de **8x8 parches activos (64 radiadores acoplados)** en color cian/amarillo brillante para beamforming y multiplexación.
    - **Con MIMO Inactivo**: Las antenas se re-configuran para mostrar **un único elemento alimentador dipolo central** en color verde (SISO).
    """)
    
    # 3D Coordinates generation for physical base station tower
    tower_h = float(st.session_state.antenna_height)
    data_tower = []
    data_foundation = []
    data_panels = []
    data_mimo_s0 = []
    data_mimo_s1 = []
    
    # Monopole column
    for z in np.linspace(0, tower_h - 1.0, 60):
        data_tower.append([0.0, 0.0, float(z), 1.0])
    # Cross arms at top
    for x_arm in np.linspace(-0.6, 0.6, 12):
        data_tower.append([float(x_arm), 0.0, tower_h - 0.5, 1.0])
    for y_arm in np.linspace(-0.6, 0.6, 12):
        data_tower.append([0.0, float(y_arm), tower_h - 0.5, 1.0])
        
    # Foundation base
    for r in np.linspace(0, 1.5, 6):
        for theta in np.linspace(0, 2*np.pi, 16):
            data_foundation.append([float(r * np.cos(theta)), float(r * np.sin(theta)), 0.0, 0.5])
            
    # Panels (chassis)
    for x in np.linspace(-0.3, 0.3, 10):
        for z in np.linspace(tower_h - 0.8, tower_h + 0.8, 15):
            data_panels.append([float(x), 0.2, float(z), 2.0])
            data_panels.append([float(x), -0.2, float(z), 2.0])
            
    # Radiators
    if st.session_state.mimo_enabled:
        # MIMO Active: 8x8 Grid of glowing cyan/yellow micro-patches
        for px in np.linspace(-0.24, 0.24, 8):
            for pz in np.linspace(tower_h - 0.6, tower_h + 0.6, 8):
                data_mimo_s0.append([float(px), 0.22, float(pz), 3.0])
                data_mimo_s1.append([float(px), -0.22, float(pz), 3.0])
    else:
        # SISO Inactive: A single central glowing green dot representing a dipole
        data_mimo_s0.append([0.0, 0.22, tower_h, 4.0])
        data_mimo_s1.append([0.0, -0.22, tower_h, 4.0])
        
    chart_3d_tower = {
        "tooltip": {},
        "visualMap": {
            "show": False,
            "min": 0,
            "max": 4,
            "inRange": {
                "color": ["#4b5563", "#6b7280", "#e5e7eb", "#06b6d4", "#22c55e"]
            }
        },
        "grid3D": {
            "boxWidth": 80,
            "boxDepth": 80,
            "boxHeight": 140,
            "viewControl": {
                "projection": "perspective",
                "autoRotate": True,
                "autoRotateSpeed": 3,
                "alpha": 15,
                "beta": 30
            }
        },
        "xAxis3D": {
            "type": "value",
            "name": "Este-Oeste (X) [m]",
            "min": -2.0,
            "max": 2.0,
            "nameTextStyle": {"color": "#ffffff", "fontSize": 12, "fontWeight": "bold"},
            "axisLabel": {"color": "#9ca3af", "fontSize": 10}
        },
        "yAxis3D": {
            "type": "value",
            "name": "Norte-Sur (Y) [m]",
            "min": -2.0,
            "max": 2.0,
            "nameTextStyle": {"color": "#ffffff", "fontSize": 12, "fontWeight": "bold"},
            "axisLabel": {"color": "#9ca3af", "fontSize": 10}
        },
        "zAxis3D": {
            "type": "value",
            "name": "Altura (Z) [m]",
            "min": 0,
            "max": int(np.ceil(tower_h + 3)),
            "nameTextStyle": {"color": "#ffffff", "fontSize": 12, "fontWeight": "bold"},
            "axisLabel": {"color": "#9ca3af", "fontSize": 10}
        },
        "series": [
            {
                "type": "scatter3D",
                "name": "Mástil Monopolo (Metal)",
                "data": data_tower,
                "symbolSize": 5.0,
                "itemStyle": {"color": "#9ca3af", "opacity": 0.9}
            },
            {
                "type": "scatter3D",
                "name": "Base de Concreto",
                "data": data_foundation,
                "symbolSize": 4.0,
                "itemStyle": {"color": "#4b5563", "opacity": 0.8}
            },
            {
                "type": "scatter3D",
                "name": "Paneles de Antena (Chasis)",
                "data": data_panels,
                "symbol": "rect",
                "symbolSize": 6.0,
                "itemStyle": {"color": "#f3f4f6", "opacity": 0.95}
            },
            {
                "type": "scatter3D",
                "name": "Radiadores Sector 1 (Norte)",
                "data": data_mimo_s0,
                "symbolSize": 8.0,
                "itemStyle": {
                    "color": "#06b6d4" if st.session_state.mimo_enabled else "#22c55e",
                    "shadowBlur": 10,
                    "shadowColor": "#06b6d4" if st.session_state.mimo_enabled else "#22c55e",
                    "opacity": 1.0
                }
            },
            {
                "type": "scatter3D",
                "name": "Radiadores Sector 2 (Sur)",
                "data": data_mimo_s1,
                "symbolSize": 8.0,
                "itemStyle": {
                    "color": "#fbbf24" if st.session_state.mimo_enabled else "#22c55e",
                    "shadowBlur": 10,
                    "shadowColor": "#fbbf24" if st.session_state.mimo_enabled else "#22c55e",
                    "opacity": 1.0
                }
            }
        ]
    }
    
    tower_json = json.dumps(chart_3d_tower)
    html_gl_tower = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
        <script src="https://cdn.jsdelivr.net/npm/echarts-gl@2.0.9/dist/echarts-gl.min.js"></script>
        <style>
            html, body, #chart-container {{
                width: 100%;
                height: 100%;
                margin: 0;
                padding: 0;
                overflow: hidden;
                background-color: #111827;
                border-radius: 16px;
            }}
        </style>
    </head>
    <body>
        <div id="chart-container"></div>
        <script type="text/javascript">
            var chartDom = document.getElementById('chart-container');
            var myChart = echarts.init(chartDom);
            var option = {tower_json};
            myChart.setOption(option);
            window.addEventListener('resize', function() {{
                myChart.resize();
            }});
        </script>
    </body>
    </html>
    """
    st.iframe(html_gl_tower, height=450)
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("📡 Diagrama de Radiación 3D Paramétrico Doble-Sector (0° y 180°)")
        st.markdown("""
        Visualiza el lóbulo de radiación directivo tridimensional completo del sitio dual-sector.
        Representa dos haz en configuración **back-to-back (Norte a 0° y Sur a 180°)** con **18 dBi** de ganancia en el haz principal.
        La coloración por gradiente representa la **ganancia de la antena en dBi** (el haz principal azul es el de mayor ganancia, mientras que las atenuaciones traseras y laterales se colorean de rojo/amarillo).
        """)
        
        # Symmetrical dual-sector antenna pattern points cloud
        data_3d_radiation = []
        u_angles = np.linspace(-np.pi/2, np.pi/2, 45)
        v_angles = np.linspace(-np.pi/2, 3*np.pi/2, 90)
        
        for u in u_angles:
            for v in v_angles:
                r = (np.cos(u) ** 6) * (np.cos(v) ** 6)
                x = r * np.cos(u) * np.sin(v)
                y = r * np.cos(u) * np.cos(v)
                z = r * np.sin(u)
                
                gain_db = 18.0 + 10 * np.log10(max(1e-3, r))
                data_3d_radiation.append([float(x), float(y), float(z), float(gain_db)])
                
        chart_3d_radiation = {
            "tooltip": {
                "formatter": "Eje X: {c0}<br>Eje Y: {c1}<br>Eje Z: {c2}<br>Ganancia: {c3} dBi"
            },
            "visualMap": {
                "show": True,
                "min": -10.0,
                "max": 18.0,
                "dimension": 3,
                "inRange": {
                    "color": ["#ef4444", "#f59e0b", "#10b981", "#3b82f6"]
                },
                "text": ["Ganancia Máx (18 dBi)", "Ganancia Mín (-10 dBi)"],
                "textStyle": {"color": "#ecf0f1", "fontSize": 10}
            },
            "xAxis3D": {
                "type": "value",
                "name": "Este-Oeste (X)",
                "nameTextStyle": {"color": "#ffffff", "fontSize": 12, "fontWeight": "bold"},
                "axisLabel": {"color": "#9ca3af", "fontSize": 10}
            },
            "yAxis3D": {
                "type": "value",
                "name": "Norte-Sur (Y)",
                "nameTextStyle": {"color": "#ffffff", "fontSize": 12, "fontWeight": "bold"},
                "axisLabel": {"color": "#9ca3af", "fontSize": 10}
            },
            "zAxis3D": {
                "type": "value",
                "name": "Altura (Z)",
                "nameTextStyle": {"color": "#ffffff", "fontSize": 12, "fontWeight": "bold"},
                "axisLabel": {"color": "#9ca3af", "fontSize": 10}
            },
            "grid3D": {
                "boxWidth": 100,
                "boxDepth": 100,
                "boxHeight": 100,
                "viewControl": {
                    "projection": "perspective",
                    "autoRotate": True,
                    "autoRotateSpeed": 5
                }
            },
            "series": [{
                "type": "scatter3D",
                "data": data_3d_radiation,
                "symbolSize": 3.0,
                "itemStyle": {
                    "opacity": 0.85
                }
            }]
        }
        
        opt_json = json.dumps(chart_3d_radiation)
        html_gl = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
            <script src="https://cdn.jsdelivr.net/npm/echarts-gl@2.0.9/dist/echarts-gl.min.js"></script>
            <style>
                html, body, #chart-container {{
                    width: 100%;
                    height: 100%;
                    margin: 0;
                    padding: 0;
                    overflow: hidden;
                    background-color: #111827;
                    border-radius: 16px;
                }}
            </style>
        </head>
        <body>
            <div id="chart-container"></div>
            <script type="text/javascript">
                var chartDom = document.getElementById('chart-container');
                var myChart = echarts.init(chartDom);
                var option = {opt_json};
                myChart.setOption(option);
                window.addEventListener('resize', function() {{
                    myChart.resize();
                }});
            </script>
        </body>
        </html>
        """
        st.iframe(html_gl, height=450)
        
    with col2:
        st.subheader("⛰️ Simulación Espacial de Propagación en 3D")
        st.markdown("""
        Representación en malla de la atenuación de potencia (RSRP en dBm) del frente electromagnético 
        conforme se propaga radialmente desde la antena seleccionada hacia el horizonte geográfico.
        Muestra la cobertura combinada de los **dos sectores (0° y 180°)** en alta resolución.
        """)
        
        # Grid calculations for 3D propagation
        dist_x = np.linspace(-300, 300, 45)
        dist_y = np.linspace(-300, 300, 45)
        
        data_3d_points = []
        for x in dist_x:
            for y in dist_y:
                d = np.sqrt(x**2 + y**2)
                angle = np.degrees(np.arctan2(x, y)) % 360
                
                # Check horizontal directivity pattern for both sectors and select the best RSRP
                best_rsrp_local = -150.0
                for azimuth in [0.0, 180.0]:
                    pat_loss = get_antenna_horizontal_pattern(angle, azimuth)
                    gain_tot = st.session_state.gain_dl_bs + pat_loss
                    
                    e_type = "los" if d < 120.0 else "nlos"
                    pl = calculate_itu_p1411_path_loss(d, st.session_state.freq_ghz, e_type)
                    pl_tot = pl + (total_atmos_loss_db_m * d) + st.session_state.building_loss
                    rsrp_val = st.session_state.tx_power_dl - st.session_state.feeder_loss + gain_tot + gain_ue - pl_tot
                    rsrp_re = rsrp_val - rsrp_power_ratio_db
                    if rsrp_re > best_rsrp_local:
                        best_rsrp_local = rsrp_re
                        
                data_3d_points.append([float(x), float(y), float(best_rsrp_local)])
                
        chart_3d_propagation = {
            "tooltip": {},
            "visualMap": {
                "show": True,
                "min": -120.0,
                "max": -40.0,
                "inRange": {
                    "color": ["#ef4444", "#f59e0b", "#10b981", "#3b82f6"]
                },
                "text": ["RSRP Excelente (-40 dBm)", "RSRP Deficiente (-120 dBm)"],
                "textStyle": {"color": "#ecf0f1", "fontSize": 10}
            },
            "xAxis3D": {
                "type": "value",
                "name": "Este-Oeste (X) [m]",
                "nameTextStyle": {"color": "#ffffff", "fontSize": 12, "fontWeight": "bold"},
                "axisLabel": {"color": "#9ca3af", "fontSize": 10}
            },
            "yAxis3D": {
                "type": "value",
                "name": "Norte-Sur (Y) [m]",
                "nameTextStyle": {"color": "#ffffff", "fontSize": 12, "fontWeight": "bold"},
                "axisLabel": {"color": "#9ca3af", "fontSize": 10}
            },
            "zAxis3D": {
                "type": "value",
                "name": "RSRP [dBm]",
                "nameTextStyle": {"color": "#ffffff", "fontSize": 12, "fontWeight": "bold"},
                "axisLabel": {"color": "#9ca3af", "fontSize": 10}
            },
            "grid3D": {
                "boxWidth": 100,
                "boxDepth": 100,
                "boxHeight": 80,
                "viewControl": {
                    "projection": "perspective"
                }
            },
            "series": [{
                "type": "bar3D",
                "data": data_3d_points,
                "shading": "lambert",
                "barSize": 1.5,
                "label": {"show": False}
            }]
        }
        
        prop_json = json.dumps(chart_3d_propagation)
        html_gl_prop = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="utf-8">
            <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
            <script src="https://cdn.jsdelivr.net/npm/echarts-gl@2.0.9/dist/echarts-gl.min.js"></script>
            <style>
                html, body, #chart-container {{
                    width: 100%;
                    height: 100%;
                    margin: 0;
                    padding: 0;
                    overflow: hidden;
                    background-color: #111827;
                    border-radius: 16px;
                }}
            </style>
        </head>
        <body>
            <div id="chart-container"></div>
            <script type="text/javascript">
                var chartDom = document.getElementById('chart-container');
                var myChart = echarts.init(chartDom);
                var option = {prop_json};
                myChart.setOption(option);
                window.addEventListener('resize', function() {{
                    myChart.resize();
                }});
            </script>
        </body>
        </html>
        """
        st.iframe(html_gl_prop, height=450)
        st.markdown("---")
    st.subheader("⛰️ Topografía 3D: Modelado de Relieve Topográfico")
    st.markdown("""
    Representación tridimensional en malla del relieve geográfico del **Valle de Atriz** y el cono volcánico del **Galeras** (al oeste/noroeste).
    Permite observar cómo la topografía andina real de Pasto bloquea o afecta físicamente la propagación en el área metropolitana.
    
    Ajuste el modelo dinámicamente:
    - **Exageración Vertical**: Use el control para levantar o bajar las cordilleras y valles para observar la topografía con mayor veracidad.
    - **Gradiente Natural**: El relieve se colorea por elevación natural, de verde bosque (valles a 2,400m) a blanco brillante (cumbres volcánicas a 3,400m).
    """)
    
    exag_terrain = st.slider("📐 Exageración Vertical del Relieve (Multiplicador)", 0.2, 3.0, 1.0, 0.1, key="exag_terrain_slider")
        
    # Generate 3D grid coordinate mesh over Pasto boundaries (optimized 20x20 mesh)
    steps_t = 20
    grid_lat_t = np.linspace(st.session_state.lat_min, st.session_state.lat_max, steps_t)
    grid_lon_t = np.linspace(st.session_state.lon_min, st.session_state.lon_max, steps_t)
    
    lat_mid_t = (st.session_state.lat_min + st.session_state.lat_max) / 2.0
    lon_mid_t = (st.session_state.lon_min + st.session_state.lon_max) / 2.0
    
    data_3d_terrain = []
    
    for lt in grid_lat_t:
        for ln in grid_lon_t:
            # Normalized local coordinates inside [-1.0, 1.0]
            x_norm = (ln - lon_mid_t) / (st.session_state.lon_max - st.session_state.lon_min) * 2.0 if (st.session_state.lon_max - st.session_state.lon_min) > 0 else 0.0
            y_norm = (lt - lat_mid_t) / (st.session_state.lat_max - st.session_state.lat_min) * 2.0 if (st.session_state.lat_max - st.session_state.lat_min) > 0 else 0.0
            
            # Map to standard stable WebGL coordinate range [-50, 50] to prevent camera projection matrix underflow
            x_scaled = x_norm * 50.0
            y_scaled = y_norm * 50.0
            
            # 1. Pasto Valley Topographical elevation model (Fractal Noise 4-Octaves)
            # Base valley height is 2527m above sea level with regional tilt
            base_elev = 2527.0 - 150.0 * x_norm + 80.0 * y_norm
            
            # Galeras Volcano in the west-northwest (approx. x = -1.2, y = 0.5)
            # Rises up to 4276m (~1750m above valley floor)
            dist_volcano_sq = (x_norm + 1.2)**2 + (y_norm - 0.5)**2
            elev_volcano = 1750.0 * np.exp(-dist_volcano_sq / 0.8)
            crater_dip = -250.0 * np.exp(-dist_volcano_sq / 0.04)
            
            # Eastern/Southern Cordilleras and mountain ridges
            m1 = 350.0 * np.sin(2.0 * x_norm) * np.cos(2.0 * y_norm)
            m2 = 120.0 * np.sin(5.5 * x_norm + 1.0) * np.cos(4.8 * y_norm - 0.5)
            m3 = 45.0 * np.sin(12.0 * x_norm) * np.sin(15.0 * y_norm)
            m4 = 15.0 * np.cos(28.0 * x_norm - 1.5) * np.cos(32.0 * y_norm + 1.0)
            elev_ridges = m1 + m2 + m3 + m4
            
            # Dampen ruggedness in the flat city basin (Atriz Valley floor)
            dist_basin_sq = (x_norm - 0.2)**2 + (y_norm + 0.2)**2
            basin_damping = np.clip(1.0 - 0.7 * np.exp(-dist_basin_sq / 0.5), 0.1, 1.0)
            
            elev_abs = base_elev + (elev_volcano + crater_dip) + (elev_ridges * basin_damping)
            
            # Scale elevation to relative Z-axis (2400m base floor)
            elev_relative = max(0.0, elev_abs - 2400.0)
            z_val = elev_relative * exag_terrain
            
            data_3d_terrain.append([round(float(x_scaled), 1), round(float(y_scaled), 1), round(float(z_val), 1)])
            
    chart_3d_terrain = {
        "tooltip": {},
        "visualMap": {
            "show": True,
            "min": 0.0,
            "max": 1200.0,
            "inRange": {
                "color": ["#065f46", "#10b981", "#a7f3d0", "#ffffff"]
            },
            "text": ["m.s.n.m. (Alto)", "m.s.n.m. (Bajo)"],
            "textStyle": {"color": "#ecf0f1", "fontSize": 10}
        },
        "xAxis3D": {
            "type": "value",
            "name": "Oeste - Este (X)",
            "nameTextStyle": {"color": "#ffffff", "fontSize": 12, "fontWeight": "bold"},
            "axisLabel": {"color": "#9ca3af", "fontSize": 10}
        },
        "yAxis3D": {
            "type": "value",
            "name": "Sur - Norte (Y)",
            "nameTextStyle": {"color": "#ffffff", "fontSize": 12, "fontWeight": "bold"},
            "axisLabel": {"color": "#9ca3af", "fontSize": 10}
        },
        "zAxis3D": {
            "type": "value",
            "name": "Relieve Relativo [m]",
            "nameTextStyle": {"color": "#ffffff", "fontSize": 12, "fontWeight": "bold"},
            "axisLabel": {"color": "#9ca3af", "fontSize": 10}
        },
        "grid3D": {
            "boxWidth": 100,
            "boxDepth": 100,
            "boxHeight": 65,
            "viewControl": {
                "projection": "perspective"
            }
        },
        "series": [{
            "type": "bar3D",
            "data": data_3d_terrain,
            "shading": "lambert",
            "barSize": 4.3,
            "label": {"show": False}
        }]
    }
    
    terrain_json = json.dumps(chart_3d_terrain)
    html_gl_terrain = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
        <script src="https://cdn.jsdelivr.net/npm/echarts-gl@2.0.9/dist/echarts-gl.min.js"></script>
        <style>
            html, body, #chart-container {{
                width: 100%;
                height: 100%;
                margin: 0;
                padding: 0;
                overflow: hidden;
                background-color: #111827;
                border-radius: 16px;
            }}
        </style>
    </head>
    <body>
        <div id="chart-container"></div>
        <script type="text/javascript">
            var chartDom = document.getElementById('chart-container');
            var myChart = echarts.init(chartDom);
            var option = {terrain_json};
            myChart.setOption(option);
            window.addEventListener('resize', function() {{
                myChart.resize();
            }});
        </script>
    </body>
    </html>
    """
    st.iframe(html_gl_terrain, height=500)

    st.markdown("---")
    st.subheader("🚀 Simulación 3D de Capacidad y Velocidad Pico de Descarga (Throughput DL)")
    st.markdown("""
    Representación tridimensional de la capacidad pico de transferencia de datos en el espacio aéreo del sitio. 
    Permite observar cómo la velocidad de descarga decae desde **1.5 Gbps (en el núcleo azul cercano)** hasta **0 Mbps (en las esquinas rojas)** 
    debido a la atenuación de la señal por distancia, modulación adaptativa MCS (3GPP TS 38.214) y MIMO activo.
    """)
    
    # Grid calculations for 3D Capacity (Throughput optimized)
    dist_x_th = np.linspace(-200, 200, 20)
    dist_y_th = np.linspace(-200, 200, 20)
    
    data_3d_throughput = []
    for x in dist_x_th:
        for y in dist_y_th:
            d = np.sqrt(x**2 + y**2)
            angle = np.degrees(np.arctan2(x, y)) % 360
            
            # Check horizontal directivity pattern for both sectors and select the best RSRP
            best_rsrp_local = -150.0
            for azimuth in [0.0, 180.0]:
                pat_loss = get_antenna_horizontal_pattern(angle, azimuth)
                gain_tot = st.session_state.gain_dl_bs + pat_loss
                
                e_type = "los" if d < 120.0 else "nlos"
                pl = calculate_itu_p1411_path_loss(d, st.session_state.freq_ghz, e_type)
                pl_tot = pl + (total_atmos_loss_db_m * d) + st.session_state.building_loss
                rsrp_val = st.session_state.tx_power_dl - st.session_state.feeder_loss + gain_tot + gain_ue - pl_tot
                rsrp_re = rsrp_val - rsrp_power_ratio_db
                if rsrp_re > best_rsrp_local:
                    best_rsrp_local = rsrp_re
            
            # SINR calculation (assuming typical inter-cell interference levels of -90 dBm)
            serving_p = 10 ** (best_rsrp_local / 10.0)
            interf_p_lin = 10 ** (-90.0 / 10.0) * (10 ** (-15.0 / 10.0))
            noise_re_lin = 10 ** (noise_power_re_dbm / 10.0)
            
            sinr_val = 10 * np.log10(serving_p / (interf_p_lin + noise_re_lin))
            sinr_val = max(min(sinr_val, 30.0), -15.0)
            pdsch_sinr = sinr_val + 2.0
            
            q_m, coding_rate, mod_name = get_mcs_modulation_and_rate(pdsch_sinr)
            th_dl = calculate_real_throughput_mbps(dl_layers, q_m, coding_rate, num_rbs, st.session_state.numerology, dl_sym_ratio, oh_dl)
            
            data_3d_throughput.append([round(float(x), 1), round(float(y), 1), round(float(th_dl), 1)])
            
    chart_3d_throughput = {
        "tooltip": {},
        "visualMap": {
            "show": True,
            "min": 0.0,
            "max": 1500.0,
            "inRange": {
                "color": ["#ef4444", "#f59e0b", "#10b981", "#3b82f6"]
            },
            "text": ["1.5 Gbps (Máx)", "0 Mbps (Sin Conexión)"],
            "textStyle": {"color": "#ecf0f1", "fontSize": 10}
        },
        "xAxis3D": {
            "type": "value",
            "name": "Este-Oeste (X) [m]",
            "nameTextStyle": {"color": "#ffffff", "fontSize": 12, "fontWeight": "bold"},
            "axisLabel": {"color": "#9ca3af", "fontSize": 10}
        },
        "yAxis3D": {
            "type": "value",
            "name": "Norte-Sur (Y) [m]",
            "nameTextStyle": {"color": "#ffffff", "fontSize": 12, "fontWeight": "bold"},
            "axisLabel": {"color": "#9ca3af", "fontSize": 10}
        },
        "zAxis3D": {
            "type": "value",
            "name": "Throughput [Mbps]",
            "nameTextStyle": {"color": "#ffffff", "fontSize": 12, "fontWeight": "bold"},
            "axisLabel": {"color": "#9ca3af", "fontSize": 10}
        },
        "grid3D": {
            "boxWidth": 100,
            "boxDepth": 100,
            "boxHeight": 80,
            "viewControl": {
                "projection": "perspective"
            }
        },
        "series": [{
            "type": "bar3D",
            "data": data_3d_throughput,
            "shading": "lambert",
            "barSize": 16.0,  # Calibrated spacing for steps_t = 20 to merge into a premium chunky voxels mesh
            "label": {"show": False}
        }]
    }
    
    th_json = json.dumps(chart_3d_throughput)
    html_gl_th = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
        <script src="https://cdn.jsdelivr.net/npm/echarts-gl@2.0.9/dist/echarts-gl.min.js"></script>
        <style>
            html, body, #chart-container {{
                width: 100%;
                height: 100%;
                margin: 0;
                padding: 0;
                overflow: hidden;
                background-color: #111827;
                border-radius: 16px;
            }}
        </style>
    </head>
    <body>
        <div id="chart-container"></div>
        <script type="text/javascript">
            var chartDom = document.getElementById('chart-container');
            var myChart = echarts.init(chartDom);
            var option = {th_json};
            myChart.setOption(option);
            window.addEventListener('resize', function() {{
                myChart.resize();
            }});
        </script>
    </body>
    </html>
    """
    st.iframe(html_gl_th, height=500)

    st.markdown("---")
    st.subheader("📶 Análisis Técnico RF: Espectro, Portadora en el Tiempo y Demodulación QAM")
    st.markdown("""
    Esta consola científica simula e instrumenta el comportamiento físico del enlace de radio mmWave en tres dominios clave:
    
    1. **📊 Analizador de Espectro (Frecuencia Absoluta)**:
       * **¿Qué muestra?**: La distribución de potencia (dBm) por cada elemento de recurso (RE) a lo largo de la frecuencia absoluta del canal (centrada en la portadora configurada en el sidebar, ej: 31.2 GHz).
       * **Física del canal**: Muestra el ancho de banda activo útil ocupado por las subportadoras (área sombreada en cian) y los límites físicos del canal (líneas rojas a $\\pm 200$ MHz). Al activarse MIMO, se despliegan dos trazas independientes (Cian para Flujo 0 y Magenta para Flujo 1) con fluctuaciones de **desvanecimiento selectivo en frecuencia (Multipath Fading)** debido a las reflexiones urbanas de Pasto.
       
    2. **〰️ Osciloscopio de RF (Dominio del Tiempo)**:
       * **¿Qué muestra?**: La señal portadora modulada en voltaje ($V$) en un brevísimo intervalo de **0 a 300 picosegundos (ps)** a la frecuencia de 28 GHz.
       * **Física de modulación**: Trasmite de forma contigua 3 símbolos consecutivos (100 ps cada uno) modulados mediante variaciones de amplitud y fase angular. Se observa cómo se amortiguan suavemente las transiciones entre símbolos (Raised-Cosine Windowing) para evitar interferencia de canal adyacente. Los dos flujos MIMO transmiten fases independientes en paralelo sobre el espacio aéreo.
       
    3. **🎯 Diagrama de Constelación I/Q (Demodulación QAM Decodificada)**:
       * **¿Qué muestra?**: El plano cartesiano de números complejos que representa la amplitud de la portadora en fase (**Eje Horizontal - Componente I**) y en cuadratura desfocalizada a 90 grados (**Eje Vertical - Componente Q**).
       * **Entendiendo el QAM**: Para transmitir bits a altas velocidades, combinamos amplitud y fase. Por ejemplo, en **256-QAM** existen 256 combinaciones posibles (puntos ideales marcados como retículas grises). Cada combinación representa un símbolo de 8 bits.
       * **Física del Ruido y EVM (%)**: Las circunferencias blancas son los **destinos ideales** perfectos. Los puntos de color (Cian para Flujo 0, Magenta para Flujo 1) son las **muestras reales recibidas**. 
         * *En condiciones excelentes (cerca de la gNodeB)*: La relación señal/ruido es muy alta (SINR > 25 dB) y la dispersión por ruido térmico es insignificante. Los puntos recibidos se agrupan en **pequeños clusters ultra-compactos** directamente dentro de las circunferencias blancas de referencia. El **Vector de Error Magnitud (EVM)** es menor a 3.5%, permitiendo una decodificación perfecta y sin errores.
         * *En condiciones deficientes (borde de celda)*: Aumenta la atenuación del relieve y el ruido de fondo, haciendo que la SINR caiga. Esto añade una perturbación Gaussiana aleatoria que dispersa los puntos recibidos, convirtiendo los clusters compactos en **anchas nubes difusas que se solapan**. El EVM sube por encima del 15%. Cuando los clusters se superponen, el demodulador comete errores de decisión binaria, obligando al sistema a transicionar a una modulación más robusta como QPSK (4 puntos) donde la separación de distancias euclidianas entre símbolos es mucho mayor, tolerando niveles extremos de ruido.
    """)
    
    col_ctrl1, col_ctrl2 = st.columns([2, 2])
    with col_ctrl1:
        rf_point_choice = st.selectbox(
            "📍 Punto del Receptor para el Análisis RF",
            [
                "Excelente (Cercano - 25m)",
                "Medio (Intermedio - 80m)",
                f"Borde de Celda (Límite Rc - {r_coverage:.1f}m)"
            ],
            key="rf_point_choice"
        )
   
    if "Excelente" in rf_point_choice:
        dist_rf = 25.0
    elif "Medio" in rf_point_choice:
        dist_rf = 80.0
    else:
        dist_rf = r_coverage
        
    # Mathematical calculations for RF analysis
    mimo_gain = 2.2 if st.session_state.mimo_enabled else 0.0
    dl_layers = 4 if st.session_state.mimo_enabled else 1
    gain_tot = st.session_state.gain_dl_bs + mimo_gain
    gain_ue = 2.0  # Terminal UE omnidirectional gain
    
    # Path loss using ITU-R P.1411 (switching LoS and NLoS at 120m for Pasto environment)
    env_rf = "los" if dist_rf < 120.0 else "nlos"
    pl_rf = calculate_itu_p1411_path_loss(dist_rf, st.session_state.freq_ghz, env_rf)
    pl_tot_rf = pl_rf + (total_atmos_loss_db_m * dist_rf) + st.session_state.building_loss
    
    # Received RSRP power per resource element
    rsrp_val_rf = st.session_state.tx_power_dl - st.session_state.feeder_loss + gain_tot + gain_ue - pl_tot_rf
    
    # SINR calculation
    serving_p_rf = 10 ** (rsrp_val_rf / 10.0)
    interf_p_lin_rf = 10 ** (-90.0 / 10.0) * (10 ** (-15.0 / 10.0))
    noise_re_lin_rf = 10 ** (noise_power_re_dbm / 10.0)
    sinr_val_rf = 10 * np.log10(serving_p_rf / (interf_p_lin_rf + noise_re_lin_rf))
    sinr_val_rf = max(min(sinr_val_rf, 30.0), -15.0)
    pdsch_sinr_rf = sinr_val_rf + 2.0
    
    # Modulation & Coding Scheme (3GPP TS 38.214)
    q_m_rf, coding_rate_rf, mod_name_rf = get_mcs_modulation_and_rate(pdsch_sinr_rf)
    
    # If out of coverage or too weak, modulation drops
    is_out_of_coverage = rsrp_val_rf < -120.0
    if is_out_of_coverage:
        mod_display = "Sin Cobertura (Señal muy débil)"
        q_m_rf = 0
    else:
        mod_display = f"{mod_name_rf} (MCS Q_m={q_m_rf}, Tasa={coding_rate_rf/1024:.2f})"
        
    evm_percent = (10 ** (-sinr_val_rf / 20.0)) * 100.0
    evm_percent = min(max(evm_percent, 1.5), 100.0)
    if is_out_of_coverage:
        evm_display = "100.0% (Ruido Puro)"
    else:
        evm_display = f"{evm_percent:.2f}%"

    with col_ctrl2:
        st.markdown(f"""
        **Métricas de Radioenlace Calculadas:**
        - **RSRP en Receptor:** `{rsrp_val_rf:.1f} dBm`
        - **SINR Resultante:** `{sinr_val_rf:.1f} dB` | **EVM Estimado:** `{evm_display}`
        - **Modulación Activa:** `{mod_display}`
        - **Capas Espaciales MIMO:** `{dl_layers} Capa(s) ({'MIMO Activo' if st.session_state.mimo_enabled else 'MIMO Desactivado'})`
        """)

    # 1. FREQUENCY DOMAIN SPECTRUM CALCULATIONS (ABSOLUTE FREQUENCY IN GHz)
    # Active bandwidth: B_active = N_RBs * 12 * SCS / 1000 [MHz]
    scs_khz = 15 * (2 ** st.session_state.numerology)
    active_bw_mhz = num_rbs * 12 * scs_khz / 1000.0
    active_bw_ghz = active_bw_mhz / 1000.0
    total_bw_mhz = st.session_state.bw_mhz
    B_c_ghz = total_bw_mhz / 1000.0
    guard_bw_mhz = max((total_bw_mhz - active_bw_mhz) / 2.0, 1.0)
    
    # Generate absolute frequency scale points centered at freq_ghz
    freq_points_ghz = np.linspace(st.session_state.freq_ghz - 0.25, st.session_state.freq_ghz + 0.25, 185)
    
    # Noise floor level in dBm/RE
    noise_floor_base = noise_power_re_dbm
    
    stream_0_psd = []
    stream_1_psd = []
    
    for f in freq_points_ghz:
        # Standard noise floor with a small random ripple
        n_ripple = np.random.normal(0, 0.4)
        noise_level = noise_floor_base + n_ripple
        
        # Check if inside active bandwidth
        f_diff = abs(f - st.session_state.freq_ghz)
        if f_diff <= active_bw_ghz / 2.0:
            # Signal inside band: RSRP level + multipath fading ripple
            if is_out_of_coverage:
                s0_level = noise_level
                s1_level = noise_level
            else:
                # Fading ripple models frequency selective multipath (using relative MHz offset)
                f_offset_mhz = (f - st.session_state.freq_ghz) * 1000.0
                fading_amp = min(1.0 + (dist_rf / 100.0), 3.5)
                ripple_0 = fading_amp * np.cos(2 * np.pi * 0.03 * f_offset_mhz) + 0.6 * np.sin(2 * np.pi * 0.08 * f_offset_mhz + 0.5)
                s0_level = rsrp_val_rf + ripple_0
                
                if st.session_state.mimo_enabled:
                    ripple_1 = fading_amp * np.sin(2 * np.pi * 0.035 * f_offset_mhz + 0.8) + 0.7 * np.cos(2 * np.pi * 0.075 * f_offset_mhz - 0.4)
                    s1_level = rsrp_val_rf + ripple_1
                else:
                    s1_level = noise_level
        elif f_diff <= B_c_ghz / 2.0:
            # Inside Guard Band: Raised-cosine rolloff drop to noise floor
            dist_in_guard = f_diff - (active_bw_ghz / 2.0)
            ratio = dist_in_guard / (guard_bw_mhz / 1000.0)
            attenuation = 40.0 * (ratio ** 2) # dB drop
            
            if is_out_of_coverage:
                s0_level = noise_level
                s1_level = noise_level
            else:
                f_offset_mhz = (f - st.session_state.freq_ghz) * 1000.0
                fading_amp = min(1.0 + (dist_rf / 100.0), 3.5)
                ripple_0 = fading_amp * np.cos(2 * np.pi * 0.03 * f_offset_mhz) + 0.6 * np.sin(2 * np.pi * 0.08 * f_offset_mhz + 0.5)
                s0_level = max(rsrp_val_rf + ripple_0 - attenuation, noise_level)
                
                if st.session_state.mimo_enabled:
                    ripple_1 = fading_amp * np.sin(2 * np.pi * 0.035 * f_offset_mhz + 0.8) + 0.7 * np.cos(2 * np.pi * 0.075 * f_offset_mhz - 0.4)
                    s1_level = max(rsrp_val_rf + ripple_1 - attenuation, noise_level)
                else:
                    s1_level = noise_level
        else:
            # Outside channel bandwidth: pure noise floor
            s0_level = noise_level
            s1_level = noise_level
            
        stream_0_psd.append(float(s0_level))
        stream_1_psd.append(float(s1_level))

    # 2. TIME DOMAIN MODULATED SIGNAL CALCULATIONS
    # Time window: 0 to 300 picoseconds (ps)
    # fc = 28 GHz visual carrier -> Period T = 35.71 ps.
    # 3 symbols of 100 ps each.
    t_points = np.linspace(0, 300, 300)
    fc_visual = 28.0 # GHz
    
    # Amplitude scale factor according to RSRP
    if is_out_of_coverage:
        v_scale_rf = 0.0
    else:
        v_scale_rf = 10 ** ((rsrp_val_rf + 60.0) / 25.0)
        v_scale_rf = max(min(v_scale_rf, 1.1), 0.05)
        
    # Standard constellation definitions for Stream 0 and 1
    if q_m_rf == 8: # 256-QAM
        amps_s0 = [1.0, 0.4, 0.8]
        phases_s0 = [np.pi/4, 3*np.pi/4, -np.pi/3]
        amps_s1 = [0.6, 0.9, 0.4]
        phases_s1 = [-np.pi/6, -2*np.pi/3, np.pi/2]
    elif q_m_rf == 6: # 64-QAM
        amps_s0 = [0.9, 0.5, 0.75]
        phases_s0 = [np.pi/6, 5*np.pi/6, -np.pi/4]
        amps_s1 = [0.5, 0.8, 0.5]
        phases_s1 = [-np.pi/4, -3*np.pi/4, np.pi/3]
    elif q_m_rf == 4: # 16-QAM
        amps_s0 = [0.8, 0.35, 0.8]
        phases_s0 = [np.pi/4, 3*np.pi/4, -3*np.pi/4]
        amps_s1 = [0.7, 0.4, 0.6]
        phases_s1 = [-np.pi/3, -np.pi/2, np.pi/4]
    elif q_m_rf == 2: # QPSK
        amps_s0 = [0.75, 0.75, 0.75]
        phases_s0 = [np.pi/4, 3*np.pi/4, -np.pi/4]
        amps_s1 = [0.75, 0.75, 0.75]
        phases_s1 = [-np.pi/4, -3*np.pi/4, np.pi/4]
    else: # Out of coverage
        amps_s0 = [0.0, 0.0, 0.0]
        phases_s0 = [0.0, 0.0, 0.0]
        amps_s1 = [0.0, 0.0, 0.0]
        phases_s1 = [0.0, 0.0, 0.0]

    wave_0_points = []
    wave_1_points = []
    
    for t in t_points:
        # Determine active symbol index and interpolation weight for smoothing transitions
        if t < 95.0:
            a_0, p_0 = amps_s0[0], phases_s0[0]
            a_1, p_1 = amps_s1[0], phases_s1[0]
        elif t < 105.0:
            alpha = (t - 95.0) / 10.0
            a_0 = amps_s0[0] * (1 - alpha) + amps_s0[1] * alpha
            p_0 = phases_s0[0] * (1 - alpha) + phases_s0[1] * alpha
            a_1 = amps_s1[0] * (1 - alpha) + amps_s1[1] * alpha
            p_1 = phases_s1[0] * (1 - alpha) + phases_s1[1] * alpha
        elif t < 195.0:
            a_0, p_0 = amps_s0[1], phases_s0[1]
            a_1, p_1 = amps_s1[1], phases_s1[1]
        elif t < 205.0:
            alpha = (t - 195.0) / 10.0
            a_0 = amps_s0[1] * (1 - alpha) + amps_s0[2] * alpha
            p_0 = phases_s0[1] * (1 - alpha) + phases_s0[2] * alpha
            a_1 = amps_s1[1] * (1 - alpha) + amps_s1[2] * alpha
            p_1 = phases_s1[1] * (1 - alpha) + phases_s1[2] * alpha
        else:
            a_0, p_0 = amps_s0[2], phases_s0[2]
            a_1, p_1 = amps_s1[2], phases_s1[2]
            
        phase_term = 2 * np.pi * (fc_visual / 1000.0) * t
        
        # Receiver noise addition if signal is weak
        noise_std = max(0.0, 0.15 * (1.0 - v_scale_rf)) if not is_out_of_coverage else 0.25
        n0 = np.random.normal(0, noise_std)
        n1 = np.random.normal(0, noise_std)
        
        y0 = v_scale_rf * a_0 * np.cos(phase_term + p_0) + n0
        y1 = v_scale_rf * a_1 * np.cos(phase_term + p_1) + n1
        
        wave_0_points.append(float(y0))
        wave_1_points.append(float(y1))

    # 3. QAM I/Q CONSTELLATION CALCULATIONS
    ideal_grid = []
    if q_m_rf == 8: # 256-QAM
        points = np.linspace(-1.0, 1.0, 16)
        ideal_grid = [[float(i), float(q)] for i in points for q in points]
    elif q_m_rf == 6: # 64-QAM
        points = np.linspace(-0.9, 0.9, 8)
        ideal_grid = [[float(i), float(q)] for i in points for q in points]
    elif q_m_rf == 4: # 16-QAM
        points = np.linspace(-0.8, 0.8, 4)
        ideal_grid = [[float(i), float(q)] for i in points for q in points]
    elif q_m_rf == 2: # QPSK
        points = [-0.707, 0.707]
        ideal_grid = [[float(i), float(q)] for i in points for q in points]
        
    # Generate received points with dispersion based on SINR/EVM
    sigma_rf = 10 ** (-sinr_val_rf / 20.0) if not is_out_of_coverage else 1.0
    sigma_rf = min(max(sigma_rf, 0.02), 0.8)
    
    points_s0 = []
    points_s1 = []
    
    np.random.seed(42)  # Stable representation
    if len(ideal_grid) > 0:
        for _ in range(150):
            idx0 = np.random.randint(0, len(ideal_grid))
            i_id0, q_id0 = ideal_grid[idx0]
            points_s0.append([
                float(i_id0 + np.random.normal(0, sigma_rf * 0.35)),
                float(q_id0 + np.random.normal(0, sigma_rf * 0.35))
            ])
            
            if st.session_state.mimo_enabled:
                idx1 = np.random.randint(0, len(ideal_grid))
                i_id1, q_id1 = ideal_grid[idx1]
                points_s1.append([
                    float(i_id1 + np.random.normal(0, sigma_rf * 0.35)),
                    float(q_id1 + np.random.normal(0, sigma_rf * 0.35))
                ])
    else:
        for _ in range(150):
            points_s0.append([float(np.random.normal(0, 0.5)), float(np.random.normal(0, 0.5))])
            points_s1.append([float(np.random.normal(0, 0.5)), float(np.random.normal(0, 0.5))])

    # Compile ECharts 3-Column Bench Layout
    echarts_rf_options = {
        "backgroundColor": "#111827",
        "title": [
            {
                "text": "📊 Analizador de Espectro (Frecuencia Absoluta)",
                "left": "16%",
                "textAlign": "center",
                "textStyle": {"color": "#ffffff", "fontSize": 12, "fontWeight": "bold"}
            },
            {
                "text": "〰️ Osciloscopio RF (Tiempo)",
                "left": "50%",
                "textAlign": "center",
                "textStyle": {"color": "#ffffff", "fontSize": 12, "fontWeight": "bold"}
            },
            {
                "text": "🎯 Constelación I/Q (QAM Decoded)",
                "left": "83%",
                "textAlign": "center",
                "textStyle": {"color": "#ffffff", "fontSize": 12, "fontWeight": "bold"}
            }
        ],
        "tooltip": {"trigger": "axis", "axisPointer": {"type": "cross"}},
        "legend": [
            {
                "data": ["Flujo 0 (Horiz.)", "Flujo 1 (Vert.)"],
                "textStyle": {"color": "#ecf0f1", "fontSize": 9},
                "top": "8%",
                "left": "2%"
            },
            {
                "data": ["Onda Flujo 0", "Onda Flujo 1"],
                "textStyle": {"color": "#ecf0f1", "fontSize": 9},
                "top": "8%",
                "left": "36%"
            },
            {
                "data": ["Símbolos Flujo 0", "Símbolos Flujo 1"],
                "textStyle": {"color": "#ecf0f1", "fontSize": 9},
                "top": "8%",
                "left": "69%"
            }
        ],
        "grid": [
            {"left": "2%", "right": "68%", "top": "16%", "bottom": "10%", "containLabel": True},
            {"left": "35%", "right": "35%", "top": "16%", "bottom": "10%", "containLabel": True},
            {"left": "68%", "right": "2%", "top": "16%", "bottom": "10%", "containLabel": True}
        ],
        "xAxis": [
            {
                "gridIndex": 0,
                "type": "category",
                "data": [f"{f:.4f}" for f in freq_points_ghz],
                "name": "Frecuencia [GHz]",
                "nameLocation": "middle",
                "nameGap": 20,
                "nameTextStyle": {"color": "#9ca3af", "fontSize": 10},
                "axisLabel": {"color": "#9ca3af", "fontSize": 8},
                "axisLine": {"lineStyle": {"color": "#4b5563"}},
                "splitLine": {"show": True, "lineStyle": {"color": "rgba(75, 85, 99, 0.15)", "type": "dashed"}}
            },
            {
                "gridIndex": 1,
                "type": "category",
                "data": [f"{t:.0f}" for t in t_points],
                "name": "Tiempo [ps]",
                "nameLocation": "middle",
                "nameGap": 20,
                "nameTextStyle": {"color": "#9ca3af", "fontSize": 10},
                "axisLabel": {"color": "#9ca3af", "fontSize": 8},
                "axisLine": {"lineStyle": {"color": "#4b5563"}},
                "splitLine": {"show": True, "lineStyle": {"color": "rgba(75, 85, 99, 0.15)", "type": "dashed"}}
            },
            {
                "gridIndex": 2,
                "type": "value",
                "min": -1.5,
                "max": 1.5,
                "name": "Componente en Fase (I)",
                "nameLocation": "middle",
                "nameGap": 20,
                "nameTextStyle": {"color": "#9ca3af", "fontSize": 10},
                "axisLabel": {"color": "#9ca3af", "fontSize": 8},
                "axisLine": {"lineStyle": {"color": "#4b5563"}},
                "splitLine": {"show": True, "lineStyle": {"color": "rgba(75, 85, 99, 0.15)", "type": "dashed"}}
            }
        ],
        "yAxis": [
            {
                "gridIndex": 0,
                "type": "value",
                "min": -130.0,
                "max": -30.0,
                "name": "Potencia [dBm/RE]",
                "nameTextStyle": {"color": "#9ca3af", "fontSize": 10},
                "axisLabel": {"color": "#9ca3af", "fontSize": 8},
                "axisLine": {"lineStyle": {"color": "#4b5563"}},
                "splitLine": {"show": True, "lineStyle": {"color": "rgba(75, 85, 99, 0.15)", "type": "dashed"}}
            },
            {
                "gridIndex": 1,
                "type": "value",
                "min": -1.5,
                "max": 1.5,
                "name": "Amplitud [V]",
                "nameTextStyle": {"color": "#9ca3af", "fontSize": 10},
                "axisLabel": {"color": "#9ca3af", "fontSize": 8},
                "axisLine": {"lineStyle": {"color": "#4b5563"}},
                "splitLine": {"show": True, "lineStyle": {"color": "rgba(75, 85, 99, 0.15)", "type": "dashed"}}
            },
            {
                "gridIndex": 2,
                "type": "value",
                "min": -1.5,
                "max": 1.5,
                "name": "Componente Cuadratura (Q)",
                "nameTextStyle": {"color": "#9ca3af", "fontSize": 10},
                "axisLabel": {"color": "#9ca3af", "fontSize": 8},
                "axisLine": {"lineStyle": {"color": "#4b5563"}},
                "splitLine": {"show": True, "lineStyle": {"color": "rgba(75, 85, 99, 0.15)", "type": "dashed"}}
            }
        ],
        "series": [
            {
                "name": "Flujo 0 (Horiz.)",
                "xAxisIndex": 0,
                "yAxisIndex": 0,
                "type": "line",
                "showSymbol": False,
                "data": stream_0_psd,
                "lineStyle": {"color": "#06b6d4", "width": 2, "shadowBlur": 5, "shadowColor": "#06b6d4"},
                "itemStyle": {"color": "#06b6d4"},
                "markArea": {
                    "silent": True,
                    "itemStyle": {"color": "rgba(6, 182, 212, 0.04)"},
                    "data": [
                        [
                            {"xAxis": f"{(st.session_state.freq_ghz - active_bw_ghz/2.0):.4f}"},
                            {"xAxis": f"{(st.session_state.freq_ghz + active_bw_ghz/2.0):.4f}"}
                        ]
                    ]
                },
                "markLine": {
                    "silent": True,
                    "symbol": "none",
                    "lineStyle": {"color": "#ef4444", "type": "dashed", "width": 1.2},
                    "label": {"show": True, "position": "end", "formatter": "Canal", "color": "#ef4444", "fontSize": 8},
                    "data": [
                        {"xAxis": f"{(st.session_state.freq_ghz - B_c_ghz/2.0):.4f}"},
                        {"xAxis": f"{(st.session_state.freq_ghz + B_c_ghz/2.0):.4f}"},
                        {"xAxis": f"{st.session_state.freq_ghz:.4f}", "lineStyle": {"color": "#fbbf24", "type": "dotted"}, "label": {"show": True, "position": "middle", "formatter": "fc", "color": "#fbbf24", "fontSize": 8}}
                    ]
                }
            },
            {
                "name": "Flujo 1 (Vert.)",
                "xAxisIndex": 0,
                "yAxisIndex": 0,
                "type": "line",
                "showSymbol": False,
                "data": stream_1_psd if st.session_state.mimo_enabled else [],
                "lineStyle": {"color": "#d946ef", "width": 2, "shadowBlur": 5, "shadowColor": "#d946ef"},
                "itemStyle": {"color": "#d946ef"}
            },
            {
                "name": "Onda Flujo 0",
                "xAxisIndex": 1,
                "yAxisIndex": 1,
                "type": "line",
                "showSymbol": False,
                "data": wave_0_points,
                "lineStyle": {"color": "#06b6d4", "width": 1.5, "shadowBlur": 3, "shadowColor": "#06b6d4"},
                "itemStyle": {"color": "#06b6d4"}
            },
            {
                "name": "Onda Flujo 1",
                "xAxisIndex": 1,
                "yAxisIndex": 1,
                "type": "line",
                "showSymbol": False,
                "data": wave_1_points if st.session_state.mimo_enabled else [],
                "lineStyle": {"color": "#d946ef", "width": 1.5, "shadowBlur": 3, "shadowColor": "#d946ef"},
                "itemStyle": {"color": "#d946ef"}
            },
            {
                "name": "Símbolos Flujo 0",
                "xAxisIndex": 2,
                "yAxisIndex": 2,
                "type": "scatter",
                "data": points_s0,
                "symbolSize": 5,
                "itemStyle": {
                    "color": "#00f0ff", 
                    "opacity": 0.95, 
                    "shadowBlur": 6, 
                    "shadowColor": "#00f0ff"
                }
            },
            {
                "name": "Símbolos Flujo 1",
                "xAxisIndex": 2,
                "yAxisIndex": 2,
                "type": "scatter",
                "data": points_s1 if st.session_state.mimo_enabled else [],
                "symbolSize": 5,
                "itemStyle": {
                    "color": "#d946ef", 
                    "opacity": 0.95, 
                    "shadowBlur": 6, 
                    "shadowColor": "#d946ef"
                }
            },
            {
                "name": "Puntos Ideales",
                "xAxisIndex": 2,
                "yAxisIndex": 2,
                "type": "scatter",
                "symbol": "circle",
                "symbolSize": 10,
                "data": ideal_grid,
                "itemStyle": {
                    "color": "transparent",
                    "borderColor": "rgba(255, 255, 255, 0.75)",
                    "borderWidth": 1.2,
                    "opacity": 0.85
                }
            }
        ]
    }
    
    rf_json = json.dumps(echarts_rf_options)
    html_rf = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8">
        <script src="https://cdn.jsdelivr.net/npm/echarts@5.4.3/dist/echarts.min.js"></script>
        <style>
            html, body, #chart-container {{
                width: 100%;
                height: 100%;
                margin: 0;
                padding: 0;
                overflow: hidden;
                background-color: #111827;
                border-radius: 16px;
            }}
        </style>
    </head>
    <body>
        <div id="chart-container"></div>
        <script type="text/javascript">
            var chartDom = document.getElementById('chart-container');
            var myChart = echarts.init(chartDom);
            var option = {rf_json};
            myChart.setOption(option);
            window.addEventListener('resize', function() {{
                myChart.resize();
            }});
        </script>
    </body>
    </html>
    """
    st.iframe(html_rf, height=450)


# ---------------------------------------------------------------------
# TAB 5: EXPORTACIÓN XIRIO
# ---------------------------------------------------------------------
with tabs[4]:
    st.subheader("💾 Exportación de Parámetros Técnicos para XIRIO")
    st.markdown("""
    Esta sección genera el archivo exportable en formato **CSV compatible con Xirio**.
    """)
    
    # Generate CSV text representation
    csv_buffer = io.StringIO()
    csv_buffer.write("NOMBRE,LATITUD,LONGITUD,ALTURA_ANTENA,DIRECCION_SECTOR_1,DIRECCION_SECTOR_2,FRECUENCIA_MHZ,ANCHO_BANDA_MHZ,POTENCIA_DBM,GANANCIA_DBI,TIPO_ANTENA,TECNOLOGIA\n")
    
    for idx, (lat, lon) in enumerate(stations_coords):
        csv_buffer.write(f"gNodeB_Pasto_{idx+1:03d},{lat:.6f},{lon:.6f},25.0,0.0,180.0,{st.session_state.freq_ghz*1000:.1f},{st.session_state.bw_mhz},{st.session_state.tx_power_dl},{st.session_state.gain_dl_bs},5G_Sectorial,5G_NR_NSA\n")
        
    csv_data = csv_buffer.getvalue()
    
    st.text_area("Vista Previa del Archivo CSV Xirio", csv_data, height=250)
    
    st.download_button(
        label="📥 Descargar CSV para Xirio",
        data=csv_data,
        file_name="estaciones_5g_pasto_xirio_v2.csv",
        mime="text/csv"
    )
    
    st.success("¡Archivo generado listo para descargar! Expórtalo a Xirio para simulaciones tridimensionales profesionales.")
