# dashboard.py
# Interactive NHS KPI Dashboard
# Run with: python -m streamlit run dashboard.py

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import sqlite3
import os
from kpi_framework import KPI_FRAMEWORK, get_kpi_status

# ── PAGE CONFIG ───────────────────────────────────────────────────
st.set_page_config(
    page_title = "NHS KPI Dashboard",
    page_icon  = "🏥",
    layout     = "wide"
)

# ── NHS STYLING ───────────────────────────────────────────────────
st.markdown("""
    <style>
    .main { background-color: #f0f4f8; }
    .metric-card {
        background: white;
        border-radius: 10px;
        padding: 16px;
        border-left: 5px solid #005EB8;
        margin-bottom: 10px;
    }
    .red-card   { border-left: 5px solid #D5281B !important; }
    .amber-card { border-left: 5px solid #FFB81C !important; }
    .green-card { border-left: 5px solid #007F3B !important; }
    .section-header {
        background: #003087;
        color: white;
        padding: 8px 16px;
        border-radius: 6px;
        font-weight: bold;
        margin-bottom: 12px;
    }
    </style>
""", unsafe_allow_html=True)

# ── AUTO BUILD DATABASE ───────────────────────────────────────────
def build_if_needed():
    if not os.path.exists('nhs_kpi.db'):
        st.info("Building database for first time...")
        from loader import run_loader
        run_loader()
        st.rerun()

build_if_needed()

# ── LOAD DATA ─────────────────────────────────────────────────────
@st.cache_data
def load_scorecard():
    conn = sqlite3.connect('nhs_kpi.db')
    df   = pd.read_sql("""
        SELECT
            w.trust_name, w.region, w.trust_type, w.period,
            w.vacancy_rate_pct, w.nursing_vacancy_pct,
            w.sickness_rate_pct, w.agency_rate_pct,
            a.four_hour_target_pct, a.total_attendances,
            b.occupancy_rate_pct, b.avg_length_of_stay
        FROM workforce w
        LEFT JOIN ae_performance a
               ON w.trust_name = a.trust_name
              AND w.period     = a.period
        LEFT JOIN bed_occupancy b
               ON w.trust_name = b.trust_name
              AND w.period     = b.period
    """, conn)
    conn.close()
    return df

df = load_scorecard()

# ── HEADER ────────────────────────────────────────────────────────
col_logo, col_title = st.columns([1, 8])
with col_logo:
    st.markdown("# 🏥")
with col_title:
    st.markdown("## NHS Organisational KPI Dashboard")
    st.markdown("*Workforce · Operational · Strategic Performance | Jan–Dec 2023*")

st.markdown("---")

# ── SIDEBAR FILTERS ───────────────────────────────────────────────
st.sidebar.markdown("## 🔧 Filters")
st.sidebar.markdown("*Refine the data shown below*")

selected_regions = st.sidebar.multiselect(
    "Region",
    options = sorted(df['region'].unique()),
    default = sorted(df['region'].unique())
)

selected_types = st.sidebar.multiselect(
    "Trust Type",
    options = sorted(df['trust_type'].unique()),
    default = sorted(df['trust_type'].unique())
)

selected_period = st.sidebar.select_slider(
    "Month",
    options = sorted(df['period'].unique()),
    value   = (
        sorted(df['period'].unique())[0],
        sorted(df['period'].unique())[-1]
    )
)

# Apply filters
periods = sorted(df['period'].unique())
start_idx = list(periods).index(selected_period[0])
end_idx   = list(periods).index(selected_period[1])
selected_periods = periods[start_idx:end_idx+1]

filtered = df[
    (df['region'].isin(selected_regions))    &
    (df['trust_type'].isin(selected_types))  &
    (df['period'].isin(selected_periods))
]

if filtered.empty:
    st.warning("No data matches your filters.")
    st.stop()

# ── TOP KPI METRICS ───────────────────────────────────────────────
st.markdown('<div class="section-header">📊 National KPI Snapshot</div>',
            unsafe_allow_html=True)

avg_vacancy    = filtered['vacancy_rate_pct'].mean()
avg_sickness   = filtered['sickness_rate_pct'].mean()
avg_ae         = filtered['four_hour_target_pct'].mean()
avg_occupancy  = filtered['occupancy_rate_pct'].mean()
avg_los        = filtered['avg_length_of_stay'].mean()
total_trusts   = filtered['trust_name'].nunique()

def rag_colour(kpi_name, value):
    status = get_kpi_status(kpi_name, value)
    return {'GREEN': '🟢', 'AMBER': '🟡', 'RED': '🔴'}.get(status, '⚪')

c1, c2, c3, c4, c5, c6 = st.columns(6)

c1.metric("Trusts Analysed",       f"{total_trusts}")
c2.metric(
    f"{rag_colour('Vacancy Rate', avg_vacancy)} Vacancy Rate",
    f"{avg_vacancy:.1f}%",
    delta     = f"{avg_vacancy - 5:.1f}% above target",
    delta_color = "inverse"
)
c3.metric(
    f"{rag_colour('Sickness Absence Rate', avg_sickness)} Sickness Rate",
    f"{avg_sickness:.1f}%",
    delta     = f"{avg_sickness - 3.5:.1f}% above target",
    delta_color = "inverse"
)
c4.metric(
    f"{rag_colour('A&E 4 Hour Target', avg_ae)} A&E 4hr Target",
    f"{avg_ae:.1f}%",
    delta     = f"{avg_ae - 95:.1f}% vs 95% target",
    delta_color = "normal"
)
c5.metric(
    f"{rag_colour('Bed Occupancy Rate', avg_occupancy)} Bed Occupancy",
    f"{avg_occupancy:.1f}%",
    delta     = f"{avg_occupancy - 85:.1f}% above optimal",
    delta_color = "inverse"
)
c6.metric(
    f"{rag_colour('Average Length of Stay', avg_los)} Avg LoS",
    f"{avg_los:.1f} days",
    delta     = f"{avg_los - 4.5:.1f} days above target",
    delta_color = "inverse"
)

st.markdown("---")

# ── TABS ──────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "🗺️ Regional Overview",
    "👥 Workforce",
    "🚑 A&E Performance",
    "🛏️ Bed Occupancy",
    "⚠️ Risk Register"
])

# ════════════════════════════════════════════════════════════════
# TAB 1 — REGIONAL OVERVIEW
# ════════════════════════════════════════════════════════════════
with tab1:
    st.subheader("Regional Performance Comparison")

    regional = (
        filtered.groupby('region')
        .agg(
            avg_vacancy   = ('vacancy_rate_pct',    'mean'),
            avg_sickness  = ('sickness_rate_pct',   'mean'),
            avg_ae        = ('four_hour_target_pct','mean'),
            avg_occupancy = ('occupancy_rate_pct',  'mean'),
            trusts        = ('trust_name',          'nunique')
        )
        .reset_index()
        .round(1)
    )

    col1, col2 = st.columns(2)

    with col1:
        fig = px.bar(
            regional.sort_values('avg_ae'),
            x     = 'avg_ae',
            y     = 'region',
            orientation = 'h',
            title = 'A&E 4hr Performance by Region',
            color = 'avg_ae',
            color_continuous_scale = 'RdYlGn',
            range_color = [60, 100]
        )
        fig.add_vline(
            x=95, line_dash="dash",
            line_color="green",
            annotation_text="95% Target"
        )
        fig.add_vline(
            x=85, line_dash="dash",
            line_color="orange",
            annotation_text="85% Warning"
        )
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig2 = px.bar(
            regional.sort_values('avg_vacancy', ascending=False),
            x     = 'region',
            y     = 'avg_vacancy',
            title = 'Average Vacancy Rate by Region',
            color = 'avg_vacancy',
            color_continuous_scale = 'RdYlGn_r',
            range_color = [3, 15]
        )
        fig2.add_hline(
            y=5, line_dash="dash",
            line_color="green",
            annotation_text="5% Target"
        )
        fig2.add_hline(
            y=12, line_dash="dash",
            line_color="red",
            annotation_text="12% Critical"
        )
        st.plotly_chart(fig2, use_container_width=True)

    # Radar chart — regional profile
    st.subheader("Regional KPI Radar — Select a Region to Compare")
    selected_compare = st.multiselect(
        "Select regions to compare",
        options = sorted(regional['region'].unique()),
        default = sorted(regional['region'].unique())[:3]
    )

    if selected_compare:
        radar_data = regional[regional['region'].isin(selected_compare)]
        categories = ['avg_vacancy','avg_sickness','avg_ae','avg_occupancy']
        labels     = ['Vacancy %','Sickness %','A&E 4hr %','Bed Occupancy %']

        fig_radar = go.Figure()
        for _, row in radar_data.iterrows():
            fig_radar.add_trace(go.Scatterpolar(
                r    = [row[c] for c in categories],
                theta= labels,
                fill = 'toself',
                name = row['region']
            ))
        fig_radar.update_layout(
            polar  = dict(radialaxis=dict(visible=True)),
            title  = 'Regional KPI Radar Chart',
            height = 450
        )
        st.plotly_chart(fig_radar, use_container_width=True)

# ════════════════════════════════════════════════════════════════
# TAB 2 — WORKFORCE
# ════════════════════════════════════════════════════════════════
with tab2:
    st.subheader("Workforce Performance Analysis")

    col1, col2 = st.columns(2)

    with col1:
        # Vacancy rate distribution
        fig3 = px.histogram(
            filtered,
            x       = 'vacancy_rate_pct',
            nbins   = 30,
            title   = 'Distribution of Vacancy Rates Across Trusts',
            color_discrete_sequence = ['#005EB8']
        )
        fig3.add_vline(x=5,  line_dash="dash", line_color="green",
                       annotation_text="Target 5%")
        fig3.add_vline(x=8,  line_dash="dash", line_color="orange",
                       annotation_text="Warning 8%")
        fig3.add_vline(x=12, line_dash="dash", line_color="red",
                       annotation_text="Critical 12%")
        st.plotly_chart(fig3, use_container_width=True)

    with col2:
        # Sickness vs agency scatter
        fig4 = px.scatter(
            filtered,
            x       = 'sickness_rate_pct',
            y       = 'agency_rate_pct',
            color   = 'region',
            hover_name = 'trust_name',
            title   = 'Sickness Rate vs Agency Usage\n(Do sicker staff = more agency?)',
            labels  = {
                'sickness_rate_pct': 'Sickness Rate %',
                'agency_rate_pct'  : 'Agency Staff Rate %'
            }
        )
        st.plotly_chart(fig4, use_container_width=True)

    # Monthly workforce trends
    workforce_trend = (
        filtered.groupby('period')
        .agg(
            avg_vacancy  = ('vacancy_rate_pct',  'mean'),
            avg_sickness = ('sickness_rate_pct', 'mean'),
            avg_agency   = ('agency_rate_pct',   'mean')
        )
        .reset_index()
    )

    fig5 = px.line(
        workforce_trend.melt(
            id_vars    = 'period',
            value_vars = ['avg_vacancy','avg_sickness','avg_agency'],
            var_name   = 'Metric',
            value_name = 'Value'
        ),
        x       = 'period',
        y       = 'Value',
        color   = 'Metric',
        markers = True,
        title   = 'Workforce KPI Trends — Monthly 2023',
        labels  = {'period': 'Month', 'Value': 'Rate (%)'}
    )
    st.plotly_chart(fig5, use_container_width=True)

# ════════════════════════════════════════════════════════════════
# TAB 3 — A&E PERFORMANCE
# ════════════════════════════════════════════════════════════════
with tab3:
    st.subheader("A&E Emergency Department Performance")

    col1, col2 = st.columns(2)

    with col1:
        ae_trend = (
            filtered.groupby('period')
            .agg(avg_ae=('four_hour_target_pct','mean'))
            .reset_index()
        )
        fig6 = px.line(
            ae_trend,
            x       = 'period',
            y       = 'avg_ae',
            markers = True,
            title   = 'National A&E 4hr Performance Trend',
            labels  = {
                'period'  : 'Month',
                'avg_ae'  : 'A&E 4hr Target %'
            }
        )
        fig6.add_hline(y=95, line_dash="dash", line_color="green",
                       annotation_text="95% NHS Target")
        fig6.add_hline(y=85, line_dash="dash", line_color="orange",
                       annotation_text="85% Warning")
        fig6.add_hline(y=75, line_dash="dash", line_color="red",
                       annotation_text="75% Critical")
        fig6.update_traces(line_color='#005EB8', line_width=2.5)
        st.plotly_chart(fig6, use_container_width=True)

    with col2:
        # Best vs worst trusts
        trust_ae = (
            filtered.groupby('trust_name')['four_hour_target_pct']
            .mean()
            .reset_index()
            .sort_values('four_hour_target_pct')
        )
        fig7 = px.bar(
            trust_ae,
            x     = 'four_hour_target_pct',
            y     = 'trust_name',
            orientation = 'h',
            title = 'A&E Performance by Trust (Annual Average)',
            color = 'four_hour_target_pct',
            color_continuous_scale = 'RdYlGn',
            range_color = [60, 100]
        )
        fig7.add_vline(x=95, line_dash="dash", line_color="green")
        st.plotly_chart(fig7, use_container_width=True)

    # Winter vs non-winter
    filtered['Season'] = filtered['period'].apply(
        lambda x: 'Winter' if int(x.split('-')[1]) in [12,1,2,3]
                  else 'Non-Winter'
    )
    season_ae = (
        filtered.groupby('Season')['four_hour_target_pct']
        .mean()
        .reset_index()
    )
    fig8 = px.bar(
        season_ae,
        x     = 'Season',
        y     = 'four_hour_target_pct',
        title = 'A&E Performance: Winter vs Non-Winter',
        color = 'Season',
        color_discrete_map = {
            'Winter'    : '#D5281B',
            'Non-Winter': '#007F3B'
        }
    )
    fig8.add_hline(y=95, line_dash="dash",
                   line_color="black", annotation_text="95% Target")
    st.plotly_chart(fig8, use_container_width=True)

# ════════════════════════════════════════════════════════════════
# TAB 4 — BED OCCUPANCY
# ════════════════════════════════════════════════════════════════
with tab4:
    st.subheader("Bed Availability & Occupancy Analysis")

    col1, col2 = st.columns(2)

    with col1:
        bed_trend = (
            filtered.groupby('period')
            .agg(
                avg_occupancy = ('occupancy_rate_pct', 'mean'),
                avg_los       = ('avg_length_of_stay', 'mean')
            )
            .reset_index()
        )
        fig9 = px.line(
            bed_trend,
            x       = 'period',
            y       = 'avg_occupancy',
            markers = True,
            title   = 'Bed Occupancy Rate Trend 2023',
            labels  = {'avg_occupancy': 'Occupancy %', 'period': 'Month'}
        )
        fig9.add_hline(y=85, line_dash="dash", line_color="green",
                       annotation_text="85% Optimal")
        fig9.add_hline(y=92, line_dash="dash", line_color="orange",
                       annotation_text="92% Warning")
        fig9.add_hline(y=95, line_dash="dash", line_color="red",
                       annotation_text="95% Critical")
        st.plotly_chart(fig9, use_container_width=True)

    with col2:
        fig10 = px.scatter(
            filtered,
            x          = 'occupancy_rate_pct',
            y          = 'avg_length_of_stay',
            color      = 'region',
            hover_name = 'trust_name',
            title      = 'Bed Occupancy vs Length of Stay\n(Does fuller = longer stays?)',
            labels     = {
                'occupancy_rate_pct' : 'Bed Occupancy %',
                'avg_length_of_stay' : 'Avg Length of Stay (days)'
            }
        )
        st.plotly_chart(fig10, use_container_width=True)

# ════════════════════════════════════════════════════════════════
# TAB 5 — RISK REGISTER
# ════════════════════════════════════════════════════════════════
with tab5:
    st.subheader("⚠️ Organisational Risk Register")
    st.markdown(
        "Trusts are flagged based on how many KPIs are in RED zone. "
        "This is the view that goes to the board every month."
    )

    # Calculate risk for most recent month
    latest_period = filtered['period'].max()
    latest        = filtered[filtered['period'] == latest_period].copy()

    def calculate_risk(row):
        red_count = 0
        if get_kpi_status('Vacancy Rate', row['vacancy_rate_pct'])         == 'RED': red_count += 1
        if get_kpi_status('Sickness Absence Rate', row['sickness_rate_pct'])== 'RED': red_count += 1
        if get_kpi_status('A&E 4 Hour Target', row['four_hour_target_pct']) == 'RED': red_count += 1
        if get_kpi_status('Bed Occupancy Rate', row['occupancy_rate_pct'])  == 'RED': red_count += 1

        if red_count >= 3:   return 'CRITICAL'
        elif red_count >= 2: return 'HIGH RISK'
        elif red_count >= 1: return 'MONITOR'
        else:                return 'ON TRACK'

    latest['Risk Rating'] = latest.apply(calculate_risk, axis=1)
    latest['Red KPIs']    = latest.apply(
        lambda r: sum([
            get_kpi_status('Vacancy Rate',          r['vacancy_rate_pct'])         == 'RED',
            get_kpi_status('Sickness Absence Rate', r['sickness_rate_pct'])        == 'RED',
            get_kpi_status('A&E 4 Hour Target',     r['four_hour_target_pct'])     == 'RED',
            get_kpi_status('Bed Occupancy Rate',     r['occupancy_rate_pct'])      == 'RED',
        ]), axis=1
    )

    # Summary counts
    risk_counts = latest['Risk Rating'].value_counts()
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("🔴 Critical",   risk_counts.get('CRITICAL',  0))
    c2.metric("🟠 High Risk",  risk_counts.get('HIGH RISK', 0))
    c3.metric("🟡 Monitor",    risk_counts.get('MONITOR',   0))
    c4.metric("🟢 On Track",   risk_counts.get('ON TRACK',  0))

    st.markdown(f"*Latest period: {latest_period}*")

    # Risk register table
    risk_display = latest[[
        'trust_name', 'region', 'Risk Rating', 'Red KPIs',
        'vacancy_rate_pct', 'sickness_rate_pct',
        'four_hour_target_pct', 'occupancy_rate_pct'
    ]].sort_values(['Red KPIs', 'Risk Rating'], ascending=[False, True])

    risk_display.columns = [
        'Trust', 'Region', 'Risk Rating', 'Red KPIs',
        'Vacancy %', 'Sickness %', 'A&E 4hr %', 'Occupancy %'
    ]

    def colour_risk(val):
        if val == 'CRITICAL':  return 'background-color: #FFD9D9; font-weight: bold'
        if val == 'HIGH RISK': return 'background-color: #FFF3CD'
        if val == 'MONITOR':   return 'background-color: #FFF9E6'
        return 'background-color: #D9F0E8'

    st.dataframe(
        risk_display.style.applymap(
            colour_risk, subset=['Risk Rating']
        ),
        use_container_width = True,
        height              = 500
    )

    # Download risk register as CSV
    csv = risk_display.to_csv(index=False).encode('utf-8')
    st.download_button(
        label     = "📥 Download Risk Register as CSV",
        data      = csv,
        file_name = f'risk_register_{latest_period}.csv',
        mime      = 'text/csv'
    )

# ── FOOTER ────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "🏥 NHS KPI Dashboard · Built with Python, Streamlit & Plotly · "
    "Portfolio Project 4 · Data: NHS England Open Statistics"
)