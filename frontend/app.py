import os
import streamlit as st
import pandas as pd
import requests
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pydeck as pdk
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Malama Co2.0 | Universal OS",
    layout="wide",
    initial_sidebar_state="expanded"
)

# API URL - read from environment variable or default to localhost
API_URL = os.getenv("API_URL", "http://localhost:8000")

# Custom CSS for green/dark theme
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
    }
    .stApp {
        background-color: #0e1117;
    }
    .stSidebar {
        background-color: #1e2329;
    }
    h1, h2, h3 {
        color: #00d4aa;
    }
    .verified-badge {
        background-color: #00d4aa;
        color: #0e1117;
        padding: 8px 16px;
        border-radius: 20px;
        font-weight: bold;
        font-size: 12px;
        display: inline-block;
        margin: 10px 0;
    }
    .metric-card {
        background-color: #1e2329;
        padding: 20px;
        border-radius: 10px;
        border-left: 4px solid #00d4aa;
        margin: 10px 0;
    }
    </style>
""", unsafe_allow_html=True)

# Header with badge
col1, col2 = st.columns([3, 1])
with col1:
    st.title("🌱 Malama Co2.0")
    st.markdown("### Universal Carbon Market Operating System")
with col2:
    st.markdown('<div class="verified-badge">✓ Verified by Malama</div>', unsafe_allow_html=True)

st.divider()

# Sidebar - Onboard New Project
with st.sidebar:
    st.header("📋 Onboard New Project")
    
    with st.form("new_project_form"):
        project_name = st.text_input("Project Name", placeholder="e.g., Amazon Rainforest Restoration")
        col_lat, col_lon = st.columns(2)
        with col_lat:
            project_lat = st.number_input("Latitude", min_value=-90.0, max_value=90.0, value=0.0, step=0.0001, format="%.4f")
        with col_lon:
            project_lon = st.number_input("Longitude", min_value=-180.0, max_value=180.0, value=0.0, step=0.0001, format="%.4f")
        project_hectares = st.number_input("Hectares", min_value=0.1, value=1.0, step=0.1)
        project_type = st.selectbox("Project Type", ["Reforestation", "Afforestation", "Soil Carbon", "Blue Carbon", "Other"])
        
        submitted = st.form_submit_button("🚀 Create Project", use_container_width=True)
        
        if submitted:
            if project_name:
                try:
                    response = requests.post(
                        f"{API_URL}/projects",
                        json={
                            "name": project_name,
                            "location_lat": project_lat,
                            "location_lon": project_lon,
                            "hectares": project_hectares,
                            "project_type": project_type
                        },
                        timeout=10
                    )
                    
                    if response.status_code == 200:
                        st.success("✅ Project created successfully!")
                        st.rerun()
                    else:
                        st.error(f"Error: {response.text}")
                except requests.exceptions.RequestException as e:
                    st.error(f"Failed to connect to API: {str(e)}")
            else:
                st.warning("Please enter a project name")

# Main Dashboard
@st.cache_data(ttl=5)  # Cache for 5 seconds to reduce API calls
def fetch_projects():
    """Fetch projects from API."""
    try:
        response = requests.get(f"{API_URL}/projects", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get("success") and data.get("data"):
                return data["data"].get("projects", [])
        return []
    except requests.exceptions.RequestException:
        return []

@st.cache_data(ttl=2)  # Cache for 2 seconds for live sensors
def fetch_sensors():
    """Fetch live sensor data."""
    try:
        response = requests.get(f"{API_URL}/sensors/live", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get("success") and data.get("data"):
                return data["data"].get("sensors", [])
        return []
    except requests.exceptions.RequestException:
        return []

def fetch_carbon_analysis(lat, lon):
    """Fetch carbon analysis for a location."""
    try:
        response = requests.get(f"{API_URL}/analysis/{lat}/{lon}", timeout=10)
        if response.status_code == 200:
            data = response.json()
            if data.get("success") and data.get("data"):
                return data["data"]
        return None
    except requests.exceptions.RequestException:
        return None

# Fetch projects
projects = fetch_projects()

if not projects:
    st.info("🌍 No projects yet. Create your first project using the sidebar form!")
else:
    # Create tabs for different views
    tab1, tab2, tab3 = st.tabs(["🗺️ Map View", "📊 Live Sensors", "🌿 Carbon Analysis"])
    
    with tab1:
        st.header("Project Locations Map")
        
        # Prepare data for map
        map_data = pd.DataFrame([
            {
                "lat": p["location_lat"],
                "lon": p["location_lon"],
                "name": p["name"],
                "hectares": p["hectares"],
                "type": p["project_type"]
            }
            for p in projects
        ])
        
        if not map_data.empty:
            # Use pydeck for a more advanced map
            view_state = pdk.ViewState(
                latitude=map_data["lat"].mean() if len(map_data) > 0 else 0,
                longitude=map_data["lon"].mean() if len(map_data) > 0 else 0,
                zoom=2,
                pitch=0
            )
            
            layer = pdk.Layer(
                "ScatterplotLayer",
                data=map_data,
                get_position=["lon", "lat"],
                get_color=[0, 212, 170],  # Green color #00d4aa in RGB
                get_radius=50000,  # Radius in meters
                pickable=True,
                auto_highlight=True,
            )
            
            tooltip = {
                "html": "<b>{name}</b><br>Type: {type}<br>Size: {hectares} hectares",
                "style": {"backgroundColor": "#1e2329", "color": "#00d4aa"}
            }
            
            r = pdk.Deck(
                map_style="mapbox://styles/mapbox/dark-v10",
                initial_view_state=view_state,
                layers=[layer],
                tooltip=tooltip
            )
            
            st.pydeck_chart(r)
            
            # Also show a simple table below
            st.subheader("Project Details")
            display_df = map_data[["name", "type", "hectares", "lat", "lon"]]
            display_df.columns = ["Project Name", "Type", "Hectares", "Latitude", "Longitude"]
            st.dataframe(display_df, use_container_width=True, hide_index=True)
    
    with tab2:
        st.header("Live Sensor Monitoring")
        
        sensors = fetch_sensors()
        
        if sensors:
            # Metrics columns
            col1, col2, col3 = st.columns(3)
            
            # Calculate averages
            avg_temp = sum(s["last_reading"]["temperature_celsius"] for s in sensors) / len(sensors)
            avg_moisture = sum(s["last_reading"]["soil_moisture_percent"] for s in sensors) / len(sensors)
            # Mock CO2 reading (since sensors don't have it)
            avg_co2 = 420 + (avg_temp - 20) * 2  # Simple correlation
            
            with col1:
                st.metric(
                    "🌡️ Average Temperature",
                    f"{avg_temp:.1f}°C",
                    delta=f"{avg_temp - 25:.1f}°C" if avg_temp != 25 else None
                )
            
            with col2:
                st.metric(
                    "💧 Average Soil Moisture",
                    f"{avg_moisture:.1f}%",
                    delta=f"{avg_moisture - 40:.1f}%" if avg_moisture != 40 else None
                )
            
            with col3:
                st.metric(
                    "🌍 Estimated CO₂",
                    f"{avg_co2:.1f} ppm",
                    delta=f"{avg_co2 - 420:.1f} ppm" if avg_co2 != 420 else None
                )
            
            st.divider()
            
            # Real-time line chart
            st.subheader("Sensor Readings Over Time")
            
            # Create time series data (simulated)
            timestamps = pd.date_range(end=datetime.now(), periods=20, freq="1min")
            
            # Simulate sensor data over time with some variation
            temp_data = [avg_temp + (i % 5 - 2) * 0.5 for i in range(20)]
            moisture_data = [avg_moisture + (i % 7 - 3) * 1.0 for i in range(20)]
            co2_data = [avg_co2 + (i % 4 - 2) * 2.0 for i in range(20)]
            
            fig = make_subplots(
                rows=3, cols=1,
                subplot_titles=("Temperature (°C)", "Soil Moisture (%)", "CO₂ (ppm)"),
                vertical_spacing=0.1
            )
            
            fig.add_trace(
                go.Scatter(x=timestamps, y=temp_data, name="Temperature", line=dict(color="#00d4aa")),
                row=1, col=1
            )
            
            fig.add_trace(
                go.Scatter(x=timestamps, y=moisture_data, name="Soil Moisture", line=dict(color="#00d4aa")),
                row=2, col=1
            )
            
            fig.add_trace(
                go.Scatter(x=timestamps, y=co2_data, name="CO₂", line=dict(color="#00d4aa")),
                row=3, col=1
            )
            
            fig.update_layout(
                height=600,
                showlegend=False,
                plot_bgcolor="#1e2329",
                paper_bgcolor="#0e1117",
                font_color="#ffffff"
            )
            
            fig.update_xaxes(showgrid=True, gridwidth=1, gridcolor="#2a2f36")
            fig.update_yaxes(showgrid=True, gridwidth=1, gridcolor="#2a2f36")
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Sensor details table
            st.subheader("Individual Sensor Status")
            sensor_df = pd.DataFrame([
                {
                    "Sensor ID": s["id"],
                    "Status": s["status"],
                    "Temperature (°C)": s["last_reading"]["temperature_celsius"],
                    "Soil Moisture (%)": s["last_reading"]["soil_moisture_percent"]
                }
                for s in sensors
            ])
            st.dataframe(sensor_df, use_container_width=True, hide_index=True)
        else:
            st.warning("No sensor data available. Please check API connection.")
    
    with tab3:
        st.header("Carbon Analysis & Potential")
        
        if projects:
            # Project selector
            project_names = [f"{p['name']} ({p['project_type']})" for p in projects]
            selected_project_idx = st.selectbox(
                "Select a project to analyze",
                range(len(project_names)),
                format_func=lambda x: project_names[x]
            )
            
            selected_project = projects[selected_project_idx]
            
            st.info(f"📍 Analyzing: **{selected_project['name']}** at ({selected_project['location_lat']:.4f}, {selected_project['location_lon']:.4f})")
            
            # Fetch carbon analysis
            with st.spinner("🌍 Analyzing carbon potential..."):
                analysis = fetch_carbon_analysis(
                    selected_project["location_lat"],
                    selected_project["location_lon"]
                )
            
            if analysis:
                st.success("✅ Analysis complete!")
                
                # Display metrics
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric(
                        "🌿 Biomass Density",
                        f"{analysis.get('biomass_density', 0):.2f} t/ha",
                        help="Estimated biomass density in tons per hectare"
                    )
                
                with col2:
                    st.metric(
                        "🌱 Soil Carbon",
                        f"{analysis.get('soil_carbon', 0):.2f} t/ha",
                        help="Soil organic carbon content"
                    )
                
                with col3:
                    estimated_credits = analysis.get('estimated_credits', 0)
                    total_credits = estimated_credits * selected_project['hectares']
                    st.metric(
                        "💰 Estimated Credits",
                        f"{total_credits:.2f} CO₂e",
                        help=f"Total estimated carbon credits for {selected_project['hectares']} hectares"
                    )
                
                st.divider()
                
                # Visual representation
                st.subheader("Carbon Potential Breakdown")
                
                # Create a bar chart
                fig = go.Figure()
                
                fig.add_trace(go.Bar(
                    x=["Biomass Density", "Soil Carbon"],
                    y=[analysis.get('biomass_density', 0), analysis.get('soil_carbon', 0)],
                    marker_color="#00d4aa",
                    text=[f"{analysis.get('biomass_density', 0):.2f}", f"{analysis.get('soil_carbon', 0):.2f}"],
                    textposition="outside"
                ))
                
                fig.update_layout(
                    height=400,
                    plot_bgcolor="#1e2329",
                    paper_bgcolor="#0e1117",
                    font_color="#ffffff",
                    xaxis=dict(showgrid=True, gridcolor="#2a2f36"),
                    yaxis=dict(showgrid=True, gridcolor="#2a2f36", title="t/ha")
                )
                
                st.plotly_chart(fig, use_container_width=True)
                
                # Project summary card
                st.markdown("### 📋 Project Summary")
                summary_col1, summary_col2 = st.columns(2)
                
                with summary_col1:
                    st.markdown(f"""
                    **Project:** {selected_project['name']}  
                    **Type:** {selected_project['project_type']}  
                    **Size:** {selected_project['hectares']} hectares
                    """)
                
                with summary_col2:
                    st.markdown(f"""
                    **Location:** {selected_project['location_lat']:.4f}°N, {selected_project['location_lon']:.4f}°E  
                    **Credits per hectare:** {estimated_credits:.2f} CO₂e  
                    **Total potential:** {total_credits:.2f} CO₂e
                    """)
            else:
                st.error("Failed to fetch carbon analysis. Please try again.")
        else:
            st.info("No projects available for analysis.")

# Footer
st.divider()
st.markdown(
    "<div style='text-align: center; color: #666; padding: 20px;'>"
    "🌱 Malama Co2.0 | Universal Carbon Market Operating System | "
    "<span style='color: #00d4aa;'>Verified by Malama</span>"
    "</div>",
    unsafe_allow_html=True
)

