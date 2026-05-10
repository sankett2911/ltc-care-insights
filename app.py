import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np
import os
import requests

st.set_page_config(
    page_title="LTC Care Insights",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
    .metric-card {
        background: #f8f9fa;
        border-radius: 10px;
        padding: 16px 20px;
        border-left: 4px solid #0066cc;
    }
    .metric-value { font-size: 28px; font-weight: 700; color: #0066cc; }
    .metric-label { font-size: 13px; color: #666; margin-top: 2px; }
    .star-rating { color: #f4a100; font-size: 18px; }
    .insight-box {
        background: #eef4ff;
        border-radius: 10px;
        padding: 16px 20px;
        border-left: 4px solid #0066cc;
        font-size: 14px;
        line-height: 1.7;
        color: #1a1a2e;
    }
    .section-header {
        font-size: 15px;
        font-weight: 600;
        color: #333;
        margin-bottom: 8px;
        padding-bottom: 6px;
        border-bottom: 1px solid #e0e0e0;
    }
    div[data-testid="stSidebar"] { background: #f0f4f8; }
</style>
""", unsafe_allow_html=True)


@st.cache_data(ttl=3600)
def load_data():
    provider_path = "data/nh_providers.csv"
    quality_path = "data/nh_quality_measures.csv"
    if not os.path.exists(provider_path):
        st.error("Data not found. Run `python generate_data.py` first.")
        st.stop()
    providers = pd.read_csv(provider_path)
    quality = pd.read_csv(quality_path)
    return providers, quality


def star_display(rating):
    rating = int(rating) if not pd.isna(rating) else 0
    return "★" * rating + "☆" * (5 - rating)


def rating_color(rating):
    colors = {1: "#d32f2f", 2: "#f57c00", 3: "#fbc02d", 4: "#388e3c", 5: "#1565c0"}
    return colors.get(int(rating), "#999")


def get_ai_insight(facility_data, api_key=None):
    if not api_key:
        return None
    prompt = f"""You are a healthcare data analyst. Summarize this long-term care facility's performance in 3 concise sentences for a care operations team. Be specific about what is strong, what needs attention, and one actionable recommendation.

Facility: {facility_data.get('PROVNAME', 'Unknown')}
State: {facility_data.get('STATE')}
Overall Rating: {facility_data.get('OVERALL_RATING')}/5 stars
Health Inspection Rating: {facility_data.get('HEALTH_INSPECTION_RATING')}/5
Staffing Rating: {facility_data.get('STAFFING_RATING')}/5
Quality Rating: {facility_data.get('QUALITY_RATING')}/5
RN Hours per Resident per Day: {facility_data.get('ADJUSTED_RN_STAFFING_HOURS_PER_RESIDENT_PER_DAY')}
Total Nurse Hours per Resident per Day: {facility_data.get('ADJUSTED_TOTAL_NURSE_STAFFING_HOURS_PER_RESIDENT_PER_DAY')}
Number of Deficiencies: {facility_data.get('NUMBER_OF_DEFICIENCIES')}
Total Fines: ${facility_data.get('TOTAL_AMOUNT_OF_FINES_IN_DOLLARS', 0):,.0f}
Substantiated Complaints: {facility_data.get('NUMBER_OF_SUBSTANTIATED_COMPLAINTS')}
Beds: {facility_data.get('BEDCERT')} | Residents: {facility_data.get('RESTOT')}
Ownership: {facility_data.get('OWNERSHIP')}"""

    try:
        response = requests.post(
            "https://api.anthropic.com/v1/messages",
            headers={"Content-Type": "application/json"},
            json={
                "model": "claude-sonnet-4-20250514",
                "max_tokens": 250,
                "messages": [{"role": "user", "content": prompt}]
            },
            timeout=15
        )
        if response.status_code == 200:
            return response.json()["content"][0]["text"]
    except Exception:
        pass
    return None


providers, quality = load_data()

with st.expander("👋 Welcome — How to use this dashboard", expanded=False):
    st.markdown("""
    This dashboard analyzes **4,370 long-term care facilities** across 20 US states using data that mirrors the
    [CMS Nursing Home Care Compare](https://data.cms.gov/provider-data/topics/nursing-homes) schema —
    the same dataset used by PointClickCare, Amedisys, and other major post-acute care operators.

    **Start here:**
    - Use the **sidebar filters** to narrow by state, ownership type, star rating, or bed count
    - Head to **Overview** to see how ratings, staffing, and deficiencies relate to each other
    - Go to **Facility Explorer** to search any facility and see its full profile
    - Try **Staffing & Quality** to understand which quality measures vary most by ownership type
    - Use **State Comparison** to benchmark any state against the national picture

    **Try these specific examples:**
    - Filter to **North Carolina** → see how Atrium Health and Novant-adjacent facilities compare
    - In Facility Explorer, sort by **Number of Deficiencies descending** → identify highest-risk facilities
    - In State Comparison, switch metric to **% Facilities Rated 4+ Stars** → see which states have the healthiest care ecosystems
    - Select any facility in Explorer, then hit **Generate AI Insight** (requires API key) for a plain-English performance summary

    **Stack:** Python · Pandas · Plotly · Streamlit · Claude API
    &nbsp;|&nbsp; **Built by** [Sanket Patil](https://linkedin.com/in/sanketpatil)
    &nbsp;|&nbsp; [GitHub](https://github.com/sankett2911/ltc-care-insights)
    """)

with st.sidebar:
    st.markdown("## 🏥 LTC Care Insights")
    st.markdown("---")

    states = sorted(providers["STATE"].unique())
    selected_state = st.selectbox("State", ["All States"] + states)

    ownership_options = ["All"] + sorted(providers["OWNERSHIP"].unique())
    selected_ownership = st.selectbox("Ownership Type", ownership_options)

    min_rating = st.slider("Minimum Overall Rating", 1, 5, 1)
    min_beds = st.slider("Minimum Bed Count", 0, 300, 0, step=10)

    st.markdown("---")
    st.markdown("### AI Insights")
    api_key = st.text_input("Claude API Key (optional)", type="password",
                            help="Enter your Anthropic API key to enable AI-generated facility summaries")

    st.markdown("---")
    st.caption("Data: CMS Nursing Home Care Compare")
    st.caption("Built by Sanket Patil")

filtered = providers.copy()
if selected_state != "All States":
    filtered = filtered[filtered["STATE"] == selected_state]
if selected_ownership != "All":
    filtered = filtered[filtered["OWNERSHIP"] == selected_ownership]
filtered = filtered[filtered["OVERALL_RATING"] >= min_rating]
filtered = filtered[filtered["BEDCERT"] >= min_beds]

st.title("Long-Term Care Facility Analytics")
st.markdown(f"Showing **{len(filtered):,}** facilities" +
            (f" in **{selected_state}**" if selected_state != "All States" else " nationwide"))

c1, c2, c3, c4, c5 = st.columns(5)
avg_overall = filtered["OVERALL_RATING"].mean()
avg_staffing = filtered["ADJUSTED_TOTAL_NURSE_STAFFING_HOURS_PER_RESIDENT_PER_DAY"].mean()
total_beds = filtered["BEDCERT"].sum()
avg_deficiencies = filtered["NUMBER_OF_DEFICIENCIES"].mean()
pct_4plus = (filtered["OVERALL_RATING"] >= 4).mean() * 100

with c1:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-value">{avg_overall:.1f}</div>
        <div class="metric-label">Avg Overall Rating</div>
    </div>""", unsafe_allow_html=True)
with c2:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-value">{avg_staffing:.2f}</div>
        <div class="metric-label">Avg Nurse Hrs/Resident/Day</div>
    </div>""", unsafe_allow_html=True)
with c3:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-value">{total_beds:,}</div>
        <div class="metric-label">Total Licensed Beds</div>
    </div>""", unsafe_allow_html=True)
with c4:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-value">{avg_deficiencies:.1f}</div>
        <div class="metric-label">Avg Deficiencies</div>
    </div>""", unsafe_allow_html=True)
with c5:
    st.markdown(f"""<div class="metric-card">
        <div class="metric-value">{pct_4plus:.0f}%</div>
        <div class="metric-label">Facilities 4+ Stars</div>
    </div>""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "🏢 Facility Explorer", "📈 Staffing & Quality", "🗺️ State Comparison"])

with tab1:
    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="section-header">Overall Rating Distribution</div>', unsafe_allow_html=True)
        rating_counts = filtered["OVERALL_RATING"].value_counts().sort_index()
        colors = ["#d32f2f", "#f57c00", "#fbc02d", "#388e3c", "#1565c0"]
        fig = go.Figure(go.Bar(
            x=[f"{i} Star{'s' if i > 1 else ''}" for i in rating_counts.index],
            y=rating_counts.values,
            marker_color=colors[:len(rating_counts)],
            text=rating_counts.values,
            textposition='outside'
        ))
        fig.update_layout(height=300, margin=dict(t=20, b=20, l=10, r=10),
                          yaxis_title="Facilities", showlegend=False,
                          plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown('<div class="section-header">Ownership Type Breakdown</div>', unsafe_allow_html=True)
        ownership_counts = filtered["OWNERSHIP"].value_counts()
        short_labels = [o.replace("For profit - ", "FP - ").replace("Non profit - ", "NP - ")
                        .replace("Government - ", "Gov - ") for o in ownership_counts.index]
        fig2 = px.pie(values=ownership_counts.values, names=short_labels,
                      color_discrete_sequence=px.colors.qualitative.Set2)
        fig2.update_layout(height=300, margin=dict(t=20, b=20, l=10, r=10),
                           paper_bgcolor='rgba(0,0,0,0)')
        fig2.update_traces(textposition='inside', textinfo='percent+label')
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)

    with col3:
        st.markdown('<div class="section-header">Rating vs Staffing Hours</div>', unsafe_allow_html=True)
        sample = filtered.sample(min(500, len(filtered)), random_state=42)
        fig3 = px.scatter(
            sample,
            x="ADJUSTED_TOTAL_NURSE_STAFFING_HOURS_PER_RESIDENT_PER_DAY",
            y="OVERALL_RATING",
            color="OVERALL_RATING",
            color_continuous_scale=["#d32f2f", "#fbc02d", "#1565c0"],
            opacity=0.6,
            labels={
                "ADJUSTED_TOTAL_NURSE_STAFFING_HOURS_PER_RESIDENT_PER_DAY": "Nurse Hours/Resident/Day",
                "OVERALL_RATING": "Overall Rating"
            }
        )
        fig3.update_layout(height=300, margin=dict(t=20, b=20, l=10, r=10),
                           plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                           coloraxis_showscale=False)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        st.markdown('<div class="section-header">Deficiencies vs Overall Rating</div>', unsafe_allow_html=True)
        fig4 = px.box(
            filtered,
            x="OVERALL_RATING",
            y="NUMBER_OF_DEFICIENCIES",
            color="OVERALL_RATING",
            color_discrete_sequence=["#d32f2f", "#f57c00", "#fbc02d", "#388e3c", "#1565c0"],
            labels={"OVERALL_RATING": "Overall Rating", "NUMBER_OF_DEFICIENCIES": "Deficiencies"}
        )
        fig4.update_layout(height=300, margin=dict(t=20, b=20, l=10, r=10),
                           plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                           showlegend=False)
        st.plotly_chart(fig4, use_container_width=True)


with tab2:
    st.markdown('<div class="section-header">Facility Explorer</div>', unsafe_allow_html=True)

    search = st.text_input("Search by facility name or city", "")
    if search:
        display_df = filtered[
            filtered["PROVNAME"].str.contains(search, case=False, na=False) |
            filtered["CITY"].str.contains(search, case=False, na=False)
        ]
    else:
        display_df = filtered

    sort_col = st.selectbox("Sort by", ["OVERALL_RATING", "STAFFING_RATING", "HEALTH_INSPECTION_RATING",
                                         "QUALITY_RATING", "NUMBER_OF_DEFICIENCIES", "BEDCERT"],
                            index=0)
    sort_asc = st.checkbox("Ascending", value=False)
    display_df = display_df.sort_values(sort_col, ascending=sort_asc).head(100)

    cols_to_show = ["PROVNAME", "STATE", "CITY", "OVERALL_RATING", "HEALTH_INSPECTION_RATING",
                    "STAFFING_RATING", "QUALITY_RATING", "BEDCERT", "NUMBER_OF_DEFICIENCIES",
                    "TOTAL_AMOUNT_OF_FINES_IN_DOLLARS", "OWNERSHIP"]
    rename_map = {
        "PROVNAME": "Facility", "STATE": "State", "CITY": "City",
        "OVERALL_RATING": "Overall", "HEALTH_INSPECTION_RATING": "Health",
        "STAFFING_RATING": "Staffing", "QUALITY_RATING": "Quality",
        "BEDCERT": "Beds", "NUMBER_OF_DEFICIENCIES": "Deficiencies",
        "TOTAL_AMOUNT_OF_FINES_IN_DOLLARS": "Fines ($)", "OWNERSHIP": "Ownership"
    }
    show_df = display_df[cols_to_show].rename(columns=rename_map)
    show_df["Fines ($)"] = show_df["Fines ($)"].apply(lambda x: f"${x:,.0f}" if x > 0 else "-")

    st.dataframe(show_df, use_container_width=True, height=340,
                 column_config={
                     "Overall": st.column_config.NumberColumn(format="%d ⭐"),
                     "Health": st.column_config.NumberColumn(format="%d ⭐"),
                     "Staffing": st.column_config.NumberColumn(format="%d ⭐"),
                     "Quality": st.column_config.NumberColumn(format="%d ⭐"),
                 })

    st.markdown("---")
    st.markdown("### Facility Deep Dive")
    facility_names = display_df["PROVNAME"].tolist()
    if facility_names:
        selected_fac_name = st.selectbox("Select a facility", facility_names)
        fac_row = display_df[display_df["PROVNAME"] == selected_fac_name].iloc[0]

        dc1, dc2, dc3 = st.columns(3)
        with dc1:
            st.markdown(f"""**{fac_row['PROVNAME']}**
            \n{fac_row['CITY']}, {fac_row['STATE']}
            \n{fac_row['OWNERSHIP']}
            \n**{fac_row['BEDCERT']}** beds &nbsp;|&nbsp; **{fac_row['RESTOT']}** residents""")
        with dc2:
            for label, key in [("Overall", "OVERALL_RATING"), ("Health Inspection", "HEALTH_INSPECTION_RATING"),
                                ("Staffing", "STAFFING_RATING"), ("Quality", "QUALITY_RATING")]:
                r = int(fac_row[key])
                color = rating_color(r)
                st.markdown(f'<span style="color:{color}">{"★"*r}{"☆"*(5-r)}</span> **{label}**',
                            unsafe_allow_html=True)
        with dc3:
            st.metric("Deficiencies", int(fac_row["NUMBER_OF_DEFICIENCIES"]))
            st.metric("Fines", f"${fac_row['TOTAL_AMOUNT_OF_FINES_IN_DOLLARS']:,.0f}")
            st.metric("RN Hrs/Resident/Day", f"{fac_row['ADJUSTED_RN_STAFFING_HOURS_PER_RESIDENT_PER_DAY']:.2f}")

        if api_key:
            if st.button("Generate AI Insight for this Facility"):
                with st.spinner("Analyzing facility data..."):
                    insight = get_ai_insight(fac_row.to_dict(), api_key)
                    if insight:
                        st.markdown(f'<div class="insight-box">💡 {insight}</div>', unsafe_allow_html=True)
                    else:
                        st.warning("Could not generate insight. Check your API key.")
        else:
            st.info("Add your Claude API key in the sidebar to generate AI-powered facility insights.")


with tab3:
    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="section-header">Staffing Hours by Rating</div>', unsafe_allow_html=True)
        staff_by_rating = filtered.groupby("OVERALL_RATING").agg(
            rn_hours=("ADJUSTED_RN_STAFFING_HOURS_PER_RESIDENT_PER_DAY", "mean"),
            total_hours=("ADJUSTED_TOTAL_NURSE_STAFFING_HOURS_PER_RESIDENT_PER_DAY", "mean")
        ).reset_index()
        fig5 = go.Figure()
        fig5.add_trace(go.Bar(name="Total Nurse Hours", x=staff_by_rating["OVERALL_RATING"],
                              y=staff_by_rating["total_hours"], marker_color="#0066cc"))
        fig5.add_trace(go.Bar(name="RN Hours", x=staff_by_rating["OVERALL_RATING"],
                              y=staff_by_rating["rn_hours"], marker_color="#66aaff"))
        fig5.update_layout(height=300, barmode='group', margin=dict(t=10, b=20, l=10, r=10),
                           xaxis_title="Overall Rating", yaxis_title="Hours/Resident/Day",
                           plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
        st.plotly_chart(fig5, use_container_width=True)

    with col2:
        st.markdown('<div class="section-header">Fines & Penalties by Ownership</div>', unsafe_allow_html=True)
        fine_by_ownership = filtered.groupby("OWNERSHIP").agg(
            avg_fines=("TOTAL_AMOUNT_OF_FINES_IN_DOLLARS", "mean"),
            avg_penalties=("TOTAL_PENALTIES", "mean")
        ).reset_index()
        fine_by_ownership["OWNERSHIP_SHORT"] = fine_by_ownership["OWNERSHIP"].str.replace(
            "For profit - ", "FP - ").str.replace("Non profit - ", "NP - ").str.replace("Government - ", "Gov - ")
        fig6 = px.bar(fine_by_ownership, x="OWNERSHIP_SHORT", y="avg_fines",
                      color="avg_fines", color_continuous_scale=["#388e3c", "#fbc02d", "#d32f2f"],
                      labels={"OWNERSHIP_SHORT": "Ownership", "avg_fines": "Avg Fines ($)"})
        fig6.update_layout(height=300, margin=dict(t=10, b=20, l=10, r=10),
                           plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                           coloraxis_showscale=False)
        st.plotly_chart(fig6, use_container_width=True)

    st.markdown('<div class="section-header">Quality Measure Breakdown</div>', unsafe_allow_html=True)
    fac_ids = filtered["PROVNUM"].tolist()
    fac_quality = quality[quality["PROVNUM"].isin(fac_ids)]
    avg_by_measure = fac_quality.groupby(["MEASURE_DESCRIPTION", "STAY_TYPE", "HIGHER_IS_BETTER"])["SCORE"].mean().reset_index()
    avg_by_measure["SCORE"] = avg_by_measure["SCORE"].round(1)
    avg_by_measure["SHORT_NAME"] = avg_by_measure["MEASURE_DESCRIPTION"].str.split(":").str[1].str.strip()
    stay_filter = st.radio("Stay Type", ["Long-Stay", "Short-Stay", "Both"], horizontal=True)
    if stay_filter != "Both":
        plot_qm = avg_by_measure[avg_by_measure["STAY_TYPE"] == stay_filter]
    else:
        plot_qm = avg_by_measure
    fig7 = px.bar(plot_qm.sort_values("SCORE", ascending=True),
                  x="SCORE", y="SHORT_NAME", orientation='h',
                  color="STAY_TYPE",
                  color_discrete_map={"Long-Stay": "#0066cc", "Short-Stay": "#00a86b"},
                  labels={"SCORE": "Average Score (%)", "SHORT_NAME": ""})
    fig7.update_layout(height=420, margin=dict(t=10, b=20, l=10, r=10),
                       plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)')
    st.plotly_chart(fig7, use_container_width=True)


with tab4:
    st.markdown('<div class="section-header">State-Level Comparison</div>', unsafe_allow_html=True)
    state_agg = providers.groupby("STATE").agg(
        avg_rating=("OVERALL_RATING", "mean"),
        total_facilities=("PROVNUM", "count"),
        avg_staffing=("ADJUSTED_TOTAL_NURSE_STAFFING_HOURS_PER_RESIDENT_PER_DAY", "mean"),
        avg_deficiencies=("NUMBER_OF_DEFICIENCIES", "mean"),
        pct_4plus=("OVERALL_RATING", lambda x: (x >= 4).mean() * 100),
        total_beds=("BEDCERT", "sum"),
    ).reset_index().round(2)

    metric_choice = st.selectbox("Metric to compare", [
        "avg_rating", "avg_staffing", "avg_deficiencies", "pct_4plus", "total_facilities"
    ], format_func=lambda x: {
        "avg_rating": "Average Overall Rating",
        "avg_staffing": "Average Nurse Hours/Resident/Day",
        "avg_deficiencies": "Average Deficiencies",
        "pct_4plus": "% Facilities Rated 4+ Stars",
        "total_facilities": "Total Facilities"
    }[x])

    fig8 = px.bar(
        state_agg.sort_values(metric_choice, ascending=False),
        x="STATE", y=metric_choice,
        color=metric_choice,
        color_continuous_scale=["#d32f2f", "#fbc02d", "#1565c0"],
        labels={"STATE": "State", metric_choice: metric_choice.replace("_", " ").title()}
    )
    fig8.update_layout(height=380, margin=dict(t=10, b=20, l=10, r=10),
                       plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                       coloraxis_showscale=False)
    st.plotly_chart(fig8, use_container_width=True)

    st.markdown('<div class="section-header">State Rankings Table</div>', unsafe_allow_html=True)
    state_display = state_agg.rename(columns={
        "STATE": "State", "avg_rating": "Avg Rating", "total_facilities": "Facilities",
        "avg_staffing": "Nurse Hrs/Day", "avg_deficiencies": "Avg Deficiencies",
        "pct_4plus": "% 4+ Stars", "total_beds": "Total Beds"
    }).sort_values("Avg Rating", ascending=False)
    st.dataframe(state_display, use_container_width=True, height=300)
