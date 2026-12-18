
# ============================================================
# DNMG CLIMATE MONITORING DASHBOARD
# Professional WMO-Inspired Climate Dashboard
# ============================================================

from pathlib import Path
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ------------------------------------------------------------
# CONFIGURATION
# ------------------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "Data" / "QC" / "Hasil_QC_DNMG.xlsx"

st.set_page_config(
    page_title="DNMG Climate Monitoring",
    page_icon="🌦️",
    layout="wide",
    initial_sidebar_state="expanded"
)

NAVY = "#102A43"
BLUE = "#2878B5"
LIGHT_BLUE = "#EAF3F8"
WHITE = "#FFFFFF"
GREY = "#627D98"

STATION_NAME = "Dili"
STATION_COUNTRY = "Timor-Leste"
STATION_LAT = -8.6333
STATION_LON = 125.5167
STATION_ELEVATION = 3

# ------------------------------------------------------------
# CUSTOM CSS
# ------------------------------------------------------------

st.markdown("""
<style>
.stApp { background-color: #F4F7FA; }
[data-testid="stSidebar"] { background-color: #102A43; }
[data-testid="stSidebar"] * { color: white !important; }
.main-title {
    color: #102A43; font-size: 30px; font-weight: 750;
}
.subtitle { color: #627D98; font-size: 14px; }
.section-title {
    color: #102A43; font-size: 21px; font-weight: 700;
}
div[data-testid="stMetric"] {
    background-color: white; padding: 18px;
    border-radius: 10px; border: 1px solid #D9E2EC;
}
div[data-testid="stMetricLabel"] { color: #627D98; }
div[data-testid="stMetricValue"] { color: #102A43; }
hr { border-color: #D9E2EC; }
</style>
""", unsafe_allow_html=True)

# ------------------------------------------------------------
# LOAD DATA
# ------------------------------------------------------------

@st.cache_data
def load_data():
    if not DATA_FILE.exists():
        raise FileNotFoundError(
            f"File data tidak ditemukan: {DATA_FILE}\n"
            "Pastikan Hasil_QC_DNMG.xlsx berada di folder Data/QC."
        )

    rainfall = pd.read_excel(DATA_FILE, sheet_name="Rainfall_QC")
    temperature = pd.read_excel(DATA_FILE, sheet_name="Temperature_QC")

    try:
        qc_summary = pd.read_excel(DATA_FILE, sheet_name="QC_Summary")
    except Exception:
        qc_summary = pd.DataFrame()

    required_rain = {"Date", "Rainfall_mm"}
    required_temp = {"Date", "Mean_Temperature_C"}

    if not required_rain.issubset(rainfall.columns):
        raise ValueError(
            "Sheet Rainfall_QC harus memiliki kolom Date dan Rainfall_mm."
        )

    if not required_temp.issubset(temperature.columns):
        raise ValueError(
            "Sheet Temperature_QC harus memiliki kolom Date "
            "dan Mean_Temperature_C."
        )

    rainfall["Date"] = pd.to_datetime(
        rainfall["Date"], errors="coerce"
    )

    temperature["Date"] = pd.to_datetime(
        temperature["Date"], errors="coerce"
    )

    rainfall["Rainfall_mm"] = pd.to_numeric(
        rainfall["Rainfall_mm"], errors="coerce"
    )

    temperature["Mean_Temperature_C"] = pd.to_numeric(
        temperature["Mean_Temperature_C"], errors="coerce"
    )

    rainfall = rainfall.dropna(
        subset=["Date"]
    ).sort_values("Date")

    temperature = temperature.dropna(
        subset=["Date"]
    ).sort_values("Date")

    return rainfall, temperature, qc_summary


try:
    rainfall, temperature, qc_summary = load_data()
except Exception as e:
    st.error(f"Data loading error: {e}")
    st.stop()

# ------------------------------------------------------------
# HELPER FUNCTIONS
# ------------------------------------------------------------

def metric_card(label, value, description=None):
    st.metric(label, value, help=description)


def create_header(title, description):
    st.markdown(
        f'<div class="main-title">{title}</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        f'<div class="subtitle">{description}</div>',
        unsafe_allow_html=True
    )

    st.markdown("---")


def monthly_rainfall():
    df = rainfall.dropna(
        subset=["Rainfall_mm"]
    ).copy()

    df["Month"] = df["Date"].dt.month

    return df.groupby("Month")["Rainfall_mm"].agg(
        ["sum", "mean", "max", "min", "count"]
    ).reset_index()


def monthly_temperature():
    df = temperature.dropna(
        subset=["Mean_Temperature_C"]
    ).copy()

    df["Month"] = df["Date"].dt.month

    return df.groupby("Month")["Mean_Temperature_C"].agg(
        ["mean", "max", "min", "count"]
    ).reset_index()


MONTHS = [
    "Jan", "Feb", "Mar", "Apr", "May", "Jun",
    "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"
]

# ------------------------------------------------------------
# SIDEBAR NAVIGATION
# ------------------------------------------------------------

st.sidebar.markdown(
    "<h2 style='color:white;'>DNMG</h2>",
    unsafe_allow_html=True
)

st.sidebar.markdown(
    "<p style='color:#BCCCDC;'>Climate Monitoring System</p>",
    unsafe_allow_html=True
)

st.sidebar.markdown("---")

pages = [
    "Climate Overview",
    "Rainfall Monitoring",
    "Temperature Monitoring",
    "Extreme Weather Review",
    "Climate Statistics",
    "Climate Trends",
    "Date Range Explorer",
    "Data Quality",
    "Station Profile & Reports",
    "Station Map"
]

page = st.sidebar.radio("NAVIGATION", pages)

st.sidebar.markdown("---")
st.sidebar.markdown("**STATION INFORMATION**")
st.sidebar.write("Station: Dili")
st.sidebar.write("Country: Timor-Leste")
st.sidebar.write("Latitude: 08°38' S")
st.sidebar.write("Longitude: 125°31' E")
st.sidebar.write("Altitude: 3 m")
st.sidebar.markdown("---")
st.sidebar.caption("DNMG | Climate Data Monitoring")

# ============================================================
# PAGE 1: CLIMATE OVERVIEW
# ============================================================

if page == "Climate Overview":

    create_header(
        "Climate Overview",
        "Climate monitoring summary for Dili, Timor-Leste"
    )

    valid_rain = rainfall["Rainfall_mm"].dropna()
    valid_temp = temperature["Mean_Temperature_C"].dropna()

    total_rain = valid_rain.sum()
    mean_temp = valid_temp.mean()
    max_rain = valid_rain.max()
    max_temp = valid_temp.max()
    min_temp = valid_temp.min()

    c1, c2, c3 = st.columns(3)

    with c1:
        metric_card(
            "TOTAL RAINFALL",
            f"{total_rain:,.1f} mm",
            "Daily observations — 2025"
        )

    with c2:
        metric_card(
            "MEAN TEMPERATURE",
            f"{mean_temp:.1f} °C",
            "Daily mean observations — 2022"
        )

    with c3:
        metric_card(
            "MAXIMUM DAILY RAINFALL",
            f"{max_rain:.1f} mm",
            "Highest valid observation"
        )

    c4, c5, c6 = st.columns(3)

    with c4:
        metric_card("MAXIMUM TEMPERATURE", f"{max_temp:.1f} °C")

    with c5:
        metric_card("MINIMUM TEMPERATURE", f"{min_temp:.1f} °C")

    with c6:
        metric_card(
            "VALID RAINFALL RECORDS",
            f"{valid_rain.count():,}"
        )

    st.markdown("---")

    left, right = st.columns(2)

    with left:
        st.markdown("### Daily Rainfall")

        fig = px.line(
            rainfall,
            x="Date",
            y="Rainfall_mm",
            title="Daily Rainfall — 2025"
        )

        fig.update_traces(line_color=BLUE)
        fig.update_layout(template="plotly_white")

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with right:
        st.markdown("### Daily Temperature")

        fig = px.line(
            temperature,
            x="Date",
            y="Mean_Temperature_C",
            title="Daily Mean Temperature — 2022"
        )

        fig.update_traces(line_color="#E09F3E")
        fig.update_layout(template="plotly_white")

        st.plotly_chart(
            fig,
            use_container_width=True
        )

# ============================================================
# PAGE 2: RAINFALL MONITORING
# ============================================================

elif page == "Rainfall Monitoring":

    create_header(
        "Rainfall Monitoring",
        "Daily precipitation monitoring and analysis"
    )

    st.metric(
        "Total Rainfall",
        f"{rainfall['Rainfall_mm'].sum():,.1f} mm"
    )

    fig = px.bar(
        rainfall,
        x="Date",
        y="Rainfall_mm",
        title="Daily Rainfall Distribution — 2025",
        color="Rainfall_mm",
        color_continuous_scale="Blues"
    )

    fig.update_layout(template="plotly_white")

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.markdown("### Rainfall Data")

    st.dataframe(
        rainfall,
        use_container_width=True,
        hide_index=True
    )

# ============================================================
# PAGE 3: TEMPERATURE MONITORING
# ============================================================

elif page == "Temperature Monitoring":

    create_header(
        "Temperature Monitoring",
        "Daily temperature observations and analysis"
    )

    c1, c2, c3 = st.columns(3)

    c1.metric(
        "Mean Temperature",
        f"{temperature['Mean_Temperature_C'].mean():.1f} °C"
    )

    c2.metric(
        "Maximum Temperature",
        f"{temperature['Mean_Temperature_C'].max():.1f} °C"
    )

    c3.metric(
        "Minimum Temperature",
        f"{temperature['Mean_Temperature_C'].min():.1f} °C"
    )

    fig = px.line(
        temperature,
        x="Date",
        y="Mean_Temperature_C",
        title="Daily Mean Temperature — 2022"
    )

    fig.update_traces(
        line=dict(color="#E09F3E", width=2)
    )

    fig.update_layout(template="plotly_white")

    st.plotly_chart(
        fig,
        use_container_width=True
    )

    st.dataframe(
        temperature,
        use_container_width=True,
        hide_index=True
    )

# ============================================================
# PAGE 4: EXTREME WEATHER REVIEW
# ============================================================

elif page == "Extreme Weather Review":

    create_header(
        "Extreme Weather Review",
        "Identification and review of extreme observations"
    )

    st.markdown("### Rainfall Extremes")

    valid_rain = rainfall.dropna(
        subset=["Rainfall_mm"]
    )

    if not valid_rain.empty:

        rain_limit = (
            valid_rain["Rainfall_mm"].mean()
            + 4 * valid_rain["Rainfall_mm"].std()
        )

        extreme_rain = valid_rain[
            valid_rain["Rainfall_mm"] > rain_limit
        ]

        st.metric(
            "Rainfall Screening Threshold",
            f"{rain_limit:.2f} mm/day"
        )

        st.dataframe(
            extreme_rain,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No valid rainfall observations are available.")

    st.markdown("### Temperature Extremes")

    valid_temp = temperature.dropna(
        subset=["Mean_Temperature_C"]
    )

    if len(valid_temp) >= 2:

        temp_mean = valid_temp["Mean_Temperature_C"].mean()
        temp_std = valid_temp["Mean_Temperature_C"].std()

        extreme_temp = valid_temp[
            (
                valid_temp["Mean_Temperature_C"]
                > temp_mean + 4 * temp_std
            )
            |
            (
                valid_temp["Mean_Temperature_C"]
                < temp_mean - 4 * temp_std
            )
        ]

        st.dataframe(
            extreme_temp,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "Insufficient valid temperature observations for screening."
        )

    st.info(
        "Extreme observations identified statistically should be reviewed "
        "before being classified as erroneous. An extreme value is not "
        "automatically an error."
    )

# ============================================================
# PAGE 5: CLIMATE STATISTICS
# ============================================================

elif page == "Climate Statistics":

    create_header(
        "Climate Statistics",
        "Monthly, mean, maximum and minimum climate statistics"
    )

    tab1, tab2 = st.tabs([
        "Rainfall Statistics",
        "Temperature Statistics"
    ])

    with tab1:

        rain_stats = monthly_rainfall()

        st.markdown("### Monthly Rainfall Statistics")

        st.dataframe(
            rain_stats,
            use_container_width=True,
            hide_index=True
        )

        fig = px.bar(
            rain_stats,
            x="Month",
            y="sum",
            title="Monthly Total Rainfall — 2025",
            labels={
                "sum": "Rainfall (mm)",
                "Month": "Month"
            }
        )

        fig.update_layout(template="plotly_white")

        st.plotly_chart(
            fig,
            use_container_width=True
        )

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Mean Daily Rainfall",
            f"{rainfall['Rainfall_mm'].mean():.2f} mm"
        )

        c2.metric(
            "Maximum Daily Rainfall",
            f"{rainfall['Rainfall_mm'].max():.2f} mm"
        )

        c3.metric(
            "Minimum Daily Rainfall",
            f"{rainfall['Rainfall_mm'].min():.2f} mm"
        )

    with tab2:

        temp_stats = monthly_temperature()

        st.markdown("### Monthly Temperature Statistics")

        st.dataframe(
            temp_stats,
            use_container_width=True,
            hide_index=True
        )

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=temp_stats["Month"],
            y=temp_stats["mean"],
            mode="lines+markers",
            name="Mean",
            line=dict(color=BLUE, width=3)
        ))

        fig.add_trace(go.Scatter(
            x=temp_stats["Month"],
            y=temp_stats["max"],
            mode="lines+markers",
            name="Maximum"
        ))

        fig.add_trace(go.Scatter(
            x=temp_stats["Month"],
            y=temp_stats["min"],
            mode="lines+markers",
            name="Minimum"
        ))

        fig.update_layout(
            title="Monthly Temperature Statistics — 2022",
            xaxis_title="Month",
            yaxis_title="Temperature (°C)",
            template="plotly_white"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

# ============================================================
# PAGE 6: CLIMATE TRENDS
# ============================================================

elif page == "Climate Trends":

    create_header(
        "Climate Trends",
        "Time-series analysis and climate variability monitoring"
    )

    st.info(
        "Rainfall data cover 2025, while temperature data cover 2022. "
        "The two variables are analysed separately because their "
        "observation periods are different."
    )

    tab1, tab2, tab3 = st.tabs([
        "Rainfall Trend",
        "Temperature Trend",
        "Climate Interpretation"
    ])

    with tab1:

        st.markdown("### Rainfall Trend Analysis")

        df = rainfall.dropna(
            subset=["Rainfall_mm"]
        ).copy()

        df["Day"] = (
            df["Date"] - df["Date"].min()
        ).dt.days

        if len(df) >= 2 and df["Day"].nunique() >= 2:

            slope, intercept = np.polyfit(
                df["Day"],
                df["Rainfall_mm"],
                1
            )

            df["Trendline"] = (
                slope * df["Day"] + intercept
            )

            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=df["Date"],
                y=df["Rainfall_mm"],
                mode="lines",
                name="Daily Rainfall",
                line=dict(color=BLUE, width=1)
            ))

            fig.add_trace(go.Scatter(
                x=df["Date"],
                y=df["Trendline"],
                mode="lines",
                name="Linear Trendline",
                line=dict(
                    color="#E09F3E",
                    width=3,
                    dash="dash"
                )
            ))

            fig.update_layout(
                title="Daily Rainfall and Linear Trendline — 2025",
                xaxis_title="Date",
                yaxis_title="Rainfall (mm)",
                template="plotly_white",
                hovermode="x unified"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            c1, c2 = st.columns(2)

            c1.metric(
                "Daily Linear Trend Slope",
                f"{slope:.4f} mm/day"
            )

            direction = (
                "Increasing" if slope > 0
                else "Decreasing" if slope < 0
                else "No linear change"
            )

            c2.metric(
                "Trend Direction",
                direction
            )

            st.caption(
                "The linear slope describes the fitted change in daily "
                "rainfall observations over this year. It does not establish "
                "a long-term climate trend."
            )

        else:
            st.info(
                "Insufficient rainfall records to calculate a trendline."
            )

        st.markdown("### Monthly Rainfall Trend")

        monthly = monthly_rainfall()

        fig = px.line(
            monthly,
            x="Month",
            y="sum",
            markers=True,
            title="Monthly Rainfall Variation — 2025",
            labels={
                "sum": "Total Rainfall (mm)",
                "Month": "Month"
            }
        )

        fig.update_traces(
            line=dict(color=BLUE, width=3)
        )

        fig.update_layout(
            xaxis=dict(
                tickmode="array",
                tickvals=list(range(1, 13)),
                ticktext=MONTHS
            ),
            template="plotly_white"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with tab2:

        st.markdown("### Temperature Trend Analysis")

        df = temperature.dropna(
            subset=["Mean_Temperature_C"]
        ).copy()

        df["Day"] = (
            df["Date"] - df["Date"].min()
        ).dt.days

        if len(df) >= 2 and df["Day"].nunique() >= 2:

            slope, intercept = np.polyfit(
                df["Day"],
                df["Mean_Temperature_C"],
                1
            )

            df["Trendline"] = (
                slope * df["Day"] + intercept
            )

            fig = go.Figure()

            fig.add_trace(go.Scatter(
                x=df["Date"],
                y=df["Mean_Temperature_C"],
                mode="lines",
                name="Daily Mean Temperature",
                line=dict(color="#E09F3E", width=1)
            ))

            fig.add_trace(go.Scatter(
                x=df["Date"],
                y=df["Trendline"],
                mode="lines",
                name="Linear Trendline",
                line=dict(
                    color=BLUE,
                    width=3,
                    dash="dash"
                )
            ))

            fig.update_layout(
                title="Daily Temperature and Linear Trendline — 2022",
                xaxis_title="Date",
                yaxis_title="Temperature (°C)",
                template="plotly_white",
                hovermode="x unified"
            )

            st.plotly_chart(
                fig,
                use_container_width=True
            )

            c1, c2 = st.columns(2)

            c1.metric(
                "Daily Linear Trend Slope",
                f"{slope:.5f} °C/day"
            )

            c2.metric(
                "Annualized Linear Slope",
                f"{slope * 365:.3f} °C/year"
            )

            st.caption(
                "Annualized slope is an extrapolation of the fitted daily "
                "trend within 2022, not an observed multi-year temperature change."
            )

        else:
            st.info(
                "Insufficient temperature records to calculate a trendline."
            )

        st.markdown("### Monthly Temperature Trend")

        monthly = monthly_temperature()

        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=monthly["Month"],
            y=monthly["mean"],
            mode="lines+markers",
            name="Monthly Mean",
            line=dict(color=BLUE, width=3)
        ))

        fig.add_trace(go.Scatter(
            x=monthly["Month"],
            y=monthly["max"],
            mode="lines+markers",
            name="Monthly Maximum"
        ))

        fig.add_trace(go.Scatter(
            x=monthly["Month"],
            y=monthly["min"],
            mode="lines+markers",
            name="Monthly Minimum"
        ))

        fig.update_layout(
            title="Monthly Temperature Variation — 2022",
            xaxis=dict(
                tickmode="array",
                tickvals=list(range(1, 13)),
                ticktext=MONTHS
            ),
            yaxis_title="Temperature (°C)",
            template="plotly_white"
        )

        st.plotly_chart(
            fig,
            use_container_width=True
        )

    with tab3:

        st.markdown("### Climate Data Interpretation")

        r_valid = rainfall["Rainfall_mm"].dropna()
        t_valid = temperature["Mean_Temperature_C"].dropna()

        st.markdown("#### Rainfall — 2025")

        if not r_valid.empty:
            st.write(
                f"- Mean daily rainfall: {r_valid.mean():.2f} mm."
            )
            st.write(
                f"- Maximum daily rainfall: {r_valid.max():.2f} mm."
            )
            st.write(
                f"- Total rainfall: {r_valid.sum():.1f} mm."
            )

        st.markdown("#### Temperature — 2022")

        if not t_valid.empty:
            st.write(
                f"- Mean temperature: {t_valid.mean():.2f} °C."
            )
            st.write(
                f"- Maximum observed mean temperature: {t_valid.max():.2f} °C."
            )
            st.write(
                f"- Minimum observed mean temperature: {t_valid.min():.2f} °C."
            )

        st.markdown("#### Interpretation")

        st.write(
            "These statistics describe the observed climate conditions "
            "during the available observation periods."
        )

        st.warning(
            "One year of rainfall and one year of temperature data are "
            "insufficient to establish long-term climate change. A multi-year "
            "record and appropriate statistical tests are needed."
        )

# ============================================================
# PAGE 7: DATE RANGE EXPLORER
# ============================================================

elif page == "Date Range Explorer":

    create_header(
        "Date Range Explorer",
        "Explore climate observations within a selected date range"
    )

    dataset = st.selectbox(
        "Select Dataset",
        ["Rainfall", "Temperature"]
    )

    df = (
        rainfall.copy()
        if dataset == "Rainfall"
        else temperature.copy()
    )

    if df.empty:

        st.info("No records are available for this dataset.")

    else:

        min_date = df["Date"].min().date()
        max_date = df["Date"].max().date()

        date_range = st.date_input(
            "Select Date Range",
            value=(min_date, max_date)
        )

        if (
            isinstance(date_range, (tuple, list))
            and len(date_range) == 2
        ):

            filtered = df[
                (df["Date"].dt.date >= date_range[0])
                & (df["Date"].dt.date <= date_range[1])
            ]

            st.metric(
                "Records Found",
                len(filtered)
            )

            st.dataframe(
                filtered,
                use_container_width=True,
                hide_index=True
            )

            st.download_button(
                "Download Selected Data",
                filtered.to_csv(index=False),
                file_name="DNMG_Selected_Data.csv",
                mime="text/csv"
            )

# ============================================================
# PAGE 8: DATA QUALITY
# ============================================================

elif page == "Data Quality":

    create_header(
        "Data Quality",
        "Quality control monitoring and data completeness"
    )

    c1, c2 = st.columns(2)

    with c1:

        st.markdown("### Rainfall Data Quality")

        total = len(rainfall)
        missing = rainfall["Rainfall_mm"].isna().sum()
        valid = total - missing

        st.metric("Total Records", total)
        st.metric("Valid Records", valid)
        st.metric("Missing Values", missing)

        st.metric(
            "Completeness",
            f"{valid / total * 100:.2f}%" if total else "N/A"
        )

    with c2:

        st.markdown("### Temperature Data Quality")

        total = len(temperature)
        missing = temperature["Mean_Temperature_C"].isna().sum()
        valid = total - missing

        st.metric("Total Records", total)
        st.metric("Valid Records", valid)
        st.metric("Missing Values", missing)

        st.metric(
            "Completeness",
            f"{valid / total * 100:.2f}%" if total else "N/A"
        )

    st.markdown("---")
    st.markdown("### QC Summary")

    if not qc_summary.empty:

        st.dataframe(
            qc_summary,
            use_container_width=True,
            hide_index=True
        )

    else:

        st.info(
            "No additional QC summary information is available."
        )

# ============================================================
# PAGE 9: STATION PROFILE & REPORTS
# ============================================================

elif page == "Station Profile & Reports":

    create_header(
        "Station Profile & Reports",
        "Station information and climate data reports"
    )

    st.markdown("### Meteorological Station Profile")

    profile = pd.DataFrame({
        "Parameter": [
            "Station Name",
            "Country",
            "Latitude",
            "Longitude",
            "Altitude",
            "Rainfall Observation Period",
            "Temperature Observation Period"
        ],

        "Information": [
            "Dili",
            "Timor-Leste",
            "08°38' S",
            "125°31' E",
            "3 metres",
            "2025",
            "2022"
        ]
    })

    st.dataframe(
        profile,
        use_container_width=True,
        hide_index=True
    )

    st.markdown("---")
    st.markdown("### Climate Data Reports")

    st.download_button(
        "Download Rainfall Data",
        rainfall.to_csv(index=False),
        file_name="DNMG_Rainfall_2025.csv",
        mime="text/csv"
    )

    st.download_button(
        "Download Temperature Data",
        temperature.to_csv(index=False),
        file_name="DNMG_Temperature_2022.csv",
        mime="text/csv"
    )

    st.download_button(
        "Download Monthly Rainfall Statistics",
        monthly_rainfall().to_csv(index=False),
        file_name="DNMG_Monthly_Rainfall_Statistics.csv",
        mime="text/csv"
    )

    st.download_button(
        "Download Monthly Temperature Statistics",
        monthly_temperature().to_csv(index=False),
        file_name="DNMG_Monthly_Temperature_Statistics.csv",
        mime="text/csv"
    )

# ============================================================
# PAGE 10: STATION MAP
# ============================================================

elif page == "Station Map":

    create_header(
        "Station Map",
        "Interactive location map of the Dili meteorological station"
    )

    st.markdown("### Dili Meteorological Station")

    m1, m2, m3 = st.columns(3)

    m1.metric("LATITUDE", "8.6333° S")
    m2.metric("LONGITUDE", "125.5167° E")
    m3.metric("ELEVATION", "3 m")

    st.markdown("---")

    station_map = go.Figure()

    station_map.add_trace(
        go.Scattermap(
            lat=[STATION_LAT],
            lon=[STATION_LON],
            mode="markers+text",

            marker=dict(
                size=17,
                color="#D1495B"
            ),

            text=["Dili Station"],
            textposition="top right",

            customdata=[[
                STATION_NAME,
                STATION_COUNTRY,
                "08°38' S",
                "125°31' E",
                f"{STATION_ELEVATION} m"
            ]],

            hovertemplate=(
                "<b>%{customdata[0]} Meteorological Station</b><br>"
                "Country: %{customdata[1]}<br>"
                "Latitude: %{customdata[2]}<br>"
                "Longitude: %{customdata[3]}<br>"
                "Elevation: %{customdata[4]}<extra></extra>"
            ),

            name="Meteorological Station"
        )
    )

    station_map.update_layout(
        map=dict(
            style="open-street-map",
            center=dict(
    lat=-8.85,
    lon=125.85
),
zoom=7
        ),

        height=600,

        margin=dict(
            l=0,
            r=0,
            t=10,
            b=0
        ),

        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        showlegend=False
    )

    st.plotly_chart(
        station_map,
        use_container_width=True,
        config={
            "scrollZoom": True,
            "displayModeBar": True
        }
    )

    st.caption(
        "Source: DNMG Meteorological Station Data | "
        "Location: Dili, Timor-Leste | "
        "Elevation: 3 m"
    )

# ========================================================
# STATION INFORMATION PANEL
# ========================================================

    st.markdown("### Station Information")

    with st.container(border=True):

        st.markdown("#### Dili Meteorological Station")

        st.caption("National Meteorological Station | DNMG | Timor-Leste")

        st.divider()

        c1, c2 = st.columns(2)

        with c1:
            st.markdown("**LOCATION DETAILS**")
            st.write("Station:", STATION_NAME)
            st.write("Country:", STATION_COUNTRY)
            st.write("Latitude:", "08°38' S")
            st.write("Longitude:", "125°31' E")

        with c2:
            st.markdown("**STATION CHARACTERISTICS**")
            st.write("Elevation:", f"{STATION_ELEVATION} m")
            st.write("Station Type:", "Meteorological")
            st.write("Status:", "Active")

        st.divider()

        st.caption("Station Metadata | DNMG | Timor-Leste")

elif page == "Station Map":

    pass

# ============================================================
# FOOTER
# ============================================================

st.markdown("---")

st.markdown(
    """
    <div style='text-align:center;color:#627D98;font-size:12px;'>
    DNMG Climate Monitoring Dashboard<br>
    Meteorological Data Analysis and Quality Control<br>
    Timor-Leste
    </div>
    """,
    unsafe_allow_html=True
)
