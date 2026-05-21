import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import json
import os
from datetime import datetime
# =====================================================
# PAGE CONFIG
# =====================================================

st.set_page_config(
    page_title="Cricket Analytics Pro",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# CUSTOM CSS
# =====================================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(to right, #0f172a, #111827);
}

.stMetric {
    background: linear-gradient(135deg, #1f2937, #111827);
    padding: 20px;
    border-radius: 16px;
    border: 1px solid #374151;
    transition: 0.3s;
}

.stMetric:hover {
    transform: scale(1.03);
    border: 1px solid #00ff99;
}

.block-container {
    padding-top: 1rem;
}

h1, h2, h3 {
    color: white;
}

[data-testid="stSidebar"] {
    background: #111827;
}

[data-testid="stDataFrame"] {
    border-radius: 15px;
    overflow: hidden;
}

.stDownloadButton button {
    background-color: #00ff99;
    color: black;
    border-radius: 10px;
    font-weight: bold;
}

.stDownloadButton button:hover {
    background-color: #00cc77;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# LOAD ALL REAL MATCH DATA
# =====================================================

@st.cache_data
def load_csv():
    return pd.read_csv("all_matches.csv")


with st.spinner("🏏 Loading Match Data..."):
    real_df = load_csv()

real_df = real_df.dropna()

if real_df.empty:
    st.error("Dataset is empty")
    st.stop()

# =====================================================
# PLAYER STATS
# =====================================================

player_stats = real_df.groupby("Batter").agg({
    "Runs": "sum",
    "Ball": "sum",
    "Six": "sum"
}).reset_index()

player_stats.columns = [
    "Player",
    "Runs",
    "Balls",
    "Sixes"
]

player_stats["Strike Rate"] = (
    player_stats["Runs"] / player_stats["Balls"]
) * 100

# =====================================================
# BOWLER STATS
# =====================================================

bowler_stats = real_df.groupby("Bowler").agg({
    "Runs": "sum",
    "Ball": "sum",
    "Wicket": "sum"
}).reset_index()

bowler_stats.columns = [
    "Bowler",
    "Runs Given",
    "Balls",
    "Wickets"
]

bowler_stats["Overs"] = (
    bowler_stats["Balls"] // 6
) + (
    bowler_stats["Balls"] % 6
) / 10

# =====================================================
# SIDEBAR
# =====================================================

st.sidebar.title("🏏 Cricket Analytics Pro")

menu = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Batting Analysis",
        "Bowling Analysis",
        "Player Comparison",
        "Match Prediction",
        "Player Insights"
    ]
)

st.sidebar.markdown("## 🔎 Player Search")

search_player = st.sidebar.text_input(
    "Search Player"
)

filtered_players = player_stats[
    player_stats["Player"].str.contains(
        search_player,
        case=False,
        na=False
    )
]["Player"].unique()
if len(filtered_players) == 0:
    st.warning("No player found")
    st.stop()

selected_player = st.sidebar.selectbox(
    "Select Player",
    filtered_players
)

# =====================================================
# DASHBOARD
# =====================================================

if menu == "Dashboard":
    st.markdown("# 🏏 Cricket Match Dashboard")
    st.caption(
    f"🕒 {datetime.now().strftime('%d %B %Y | %H:%M:%S')}"
)

    top_player = player_stats.sort_values(
    by="Runs",
    ascending=False
).iloc[0]

    st.success(
    f"🔥 Top Scorer: {top_player['Player']} - {top_player['Runs']} Runs"
)

    col1, col2, col3, col4 = st.columns(4)

    total_runs = real_df["Runs"].sum()

    total_balls = len(real_df)

    run_rate = round((total_runs / total_balls) * 6, 2)

    boundaries = len(real_df[real_df["Runs"].isin([4, 6])])

    total_wickets = bowler_stats["Wickets"].sum()

    with col1:
        st.metric("Total Runs", total_runs)

    with col2:
        st.metric("Run Rate", run_rate)

    with col3:
        st.metric("Boundaries", boundaries)

    with col4:
        st.metric("Total Wickets", total_wickets)

    st.divider()

    left, right = st.columns([2, 1])

    with left:

        fig = px.bar(
            player_stats[player_stats["Player"] == selected_player],
            x="Player",
            y="Runs",
            text="Runs",
            title="Batting Performance"
        )

        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0f172a",
            plot_bgcolor="#0f172a",
            font_color="white",
            height=450
        )

        st.plotly_chart(fig, use_container_width=True)

    with right:

        top_bowlers = bowler_stats.nlargest(5, "Wickets")

        pie = px.pie(
            top_bowlers,
            names="Bowler",
            values="Wickets",
            title="Top 10 Wicket Takers"
        )

        pie.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0f172a",
            plot_bgcolor="#0f172a",
            font_color="white",
            height=450
        )

        st.plotly_chart(pie, use_container_width=True)

    st.subheader("📊 Batting Scorecard")

    st.dataframe(
        real_df.head(1000),
        use_container_width=True
    )
    
    csv = real_df.to_csv(index=False)

    st.download_button(
    "⬇ Download Match Data",
    csv,
    "matches.csv",
    "text/csv"
)
    top_players = player_stats.sort_values(
        by="Runs",
        ascending=False
    ).head(10)

    fig = px.bar(
        top_players,
        x="Player",
        y="Runs",
        color="Runs",
        title="Top 10 Players"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0f172a",
        plot_bgcolor="#0f172a",
        font_color="white",
        height=500
    )

    st.plotly_chart(fig, use_container_width=True)

    tab1, tab2, tab3 = st.tabs([
        "Batting",
        "Bowling",
        "Stats"
    ])

    with tab1:
        st.write("Batting charts")

    with tab2:
        st.write("Bowling charts")

    with tab3:
        st.write("Stats")

# =====================================================
# BATTING ANALYSIS
# =====================================================

elif menu == "Batting Analysis":

    st.title("🏏 Advanced Batting Analysis")

    player = st.selectbox(
        "Choose Batsman",
        player_stats["Player"]
    )

    player_data = player_stats[
        player_stats["Player"] == player
    ]

    c1, c2, c3 = st.columns(3)

    with c1:
        st.metric("Runs", int(player_data["Runs"].iloc[0]))

    with c2:
        st.metric("Strike Rate", round(player_data["Strike Rate"].iloc[0], 2))

    with c3:
        st.metric("Sixes", int(player_data["Sixes"].iloc[0]))

    radar = go.Figure()

    radar.add_trace(go.Scatterpolar(
        r=[82, 90, 75, 88, 91],
        theta=['Power', 'Timing', 'Consistency', 'Aggression', 'Fitness'],
        fill='toself',
        name=player
    ))

    radar.update_layout(
        polar=dict(radialaxis=dict(visible=True)),
        showlegend=False,
        template="plotly_dark",
        height=500
    )

    st.plotly_chart(radar, use_container_width=True)

# =====================================================
# BOWLING ANALYSIS
# =====================================================

elif menu == "Bowling Analysis":

    st.title("🎯 Bowling Analytics")

    fig = px.scatter(
        bowler_stats,
        x="Overs",
        y="Wickets",
        size="Runs Given",
        color="Bowler",
        title="Bowler Impact Analysis"
    )

    fig.update_layout(
        template="plotly_dark",
        height=600
    )

    st.plotly_chart(fig, use_container_width=True)

    st.dataframe(bowler_stats, use_container_width=True)

# =====================================================
# PLAYER COMPARISON
# =====================================================

elif menu == "Player Comparison":

    st.title("⚔️ Player Comparison")

    p1 = st.selectbox(
        "Player 1",
        player_stats["Player"],
        index=0
    )

    p2 = st.selectbox(
        "Player 2",
        player_stats["Player"],
        index=1
    )

    compare = player_stats[
        player_stats["Player"].isin([p1, p2])
    ]

    fig = px.bar(
        compare,
        x="Player",
        y=["Runs", "Strike Rate"],
        barmode="group",
        title="Player Comparison"
    )

    fig.update_layout(
        template="plotly_dark",
        paper_bgcolor="#0f172a",
        plot_bgcolor="#0f172a",
        font_color="white",
        height=550
    )

    st.plotly_chart(fig, use_container_width=True)

# =====================================================
# MATCH PREDICTION
# =====================================================

elif menu == "Match Prediction":

    st.title("🤖 Match Win Prediction")

    target = st.slider("Target Score", 100, 300, 180)
    overs = st.slider("Overs Remaining", 1, 20, 8)
    wickets = st.slider("Wickets Left", 1, 10, 5)

    prediction = min(95, max(5, int((wickets * 8) + (overs * 2))))

    st.subheader(f"Winning Probability: {prediction}%")
    
    gauge = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=prediction,
            title={'text': "Win Probability"},
        )
    )

    gauge.update_layout(
    template="plotly_dark",
    paper_bgcolor="#0f172a",
    font_color="white",
    height=400
)

    st.plotly_chart(gauge, use_container_width=True)
    progress = prediction / 100

    st.progress(progress)

    if prediction > 70:
        st.success("High chance of winning")
    elif prediction > 40:
        st.warning("Competitive situation")
    else:
        st.error("Low winning probability")

# =====================================================
# TEAM INSIGHTS
# =====================================================

elif menu == "Player Insights":

    st.title("📈 Player Insights")

    insight_col1, insight_col2 = st.columns(2)

    with insight_col1:
        line = go.Figure()

        line.add_trace(go.Scatter(
            x=[1,2,3,4,5,6,7,8,9,10],
            y=[6,7,8,9,10,8,7,9,11,12],
            mode='lines+markers',
            name='Run Rate'
        ))

        line.update_layout(
            title="Run Rate Progression",
            template="plotly_dark",
            paper_bgcolor="#0f172a",
            plot_bgcolor="#0f172a",
            font_color="white",
            height=500
        )

        st.plotly_chart(line, use_container_width=True)

    with insight_col2:
        area = px.area(
            x=[1,2,3,4,5,6,7,8],
            y=[20,45,68,90,125,160,205,252],
            title="Score Progression"
        )

        area.update_layout(
            template="plotly_dark",
            paper_bgcolor="#0f172a",
            plot_bgcolor="#0f172a",
            font_color="white",
            height=500
        )

        st.plotly_chart(area, use_container_width=True)

   
# =====================================================
# FOOTER
# =====================================================

st.divider()

st.caption("Built using Python • Streamlit • Plotly • Pandas")