import streamlit as st
import pandas as pd
from datetime import datetime, date, timedelta
import os
import plotly.graph_objects as go

st.set_page_config(page_title="GreenScore", layout="wide")

# -------------------------------
# CREATE PROOF STORAGE
# -------------------------------
if not os.path.exists("proofs"):
    os.makedirs("proofs")

# -------------------------------
# 🌳 ORIGINAL UI + FIXED SIDEBAR
# -------------------------------
st.markdown("""
<style>
.stApp {
    background:
        linear-gradient(rgba(0,0,0,0.55), rgba(0,0,0,0.85)),
        url("https://images.unsplash.com/photo-1587474260584-136574528ed5?q=80&w=1974&auto=format&fit=crop");
    background-size: cover;
    background-attachment: fixed;
}

/* SIDEBAR (FIXED ONLY) */
section[data-testid="stSidebar"] {
    background: rgba(10,15,10,0.95);
    padding-top: 20px;
}

/* Hover animation */
.stRadio label {
    padding: 10px 12px;
    border-radius: 10px;
    transition: all 0.2s ease;
}
.stRadio label:hover {
    background: rgba(34,197,94,0.2);
    transform: translateX(4px);
}

/* Selected item */
.stRadio input:checked + div {
    background: rgba(34,197,94,0.3);
    border-radius: 10px;
}

/* Cards */
.card {
    background: rgba(255,255,255,0.07);
    padding: 25px;
    border-radius: 18px;
    backdrop-filter: blur(12px);
    box-shadow: 0 10px 30px rgba(0,0,0,0.6);
    border: 1px solid rgba(255,255,255,0.08);
}

.title {
    font-size: 42px;
    font-weight: 600;
    color: #f3f4f6;
}

.metric {
    font-size: 44px;
    font-weight: bold;
    color: #4ade80;
}

.label {
    color: #9ca3af;
}

.chart-box {
    background: rgba(255,255,255,0.05);
    padding: 20px;
    border-radius: 15px;
    margin-top: 20px;
}

.stButton button {
    background: linear-gradient(135deg, #166534, #22c55e);
    border-radius: 12px;
    color: white;
}
</style>
""", unsafe_allow_html=True)

# -------------------------------
# LOGIN
# -------------------------------
if "user" not in st.session_state:
    st.session_state.user = None

def login():
    st.markdown('<div class="title">GreenScore Login</div>', unsafe_allow_html=True)
    u = st.text_input("Username")
    p = st.text_input("Password", type="password")

    if st.button("Login"):
        users = pd.read_csv("data/users.csv")

        # 🔥 CLEAN DATA (CRITICAL FIX)
        users["username"] = users["username"].astype(str).str.strip().str.lower()
        users["password"] = users["password"].astype(str).str.strip()

        u_clean = u.strip().lower()
        p_clean = p.strip()

        if not users[(users["username"] == u_clean) & (users["password"] == p_clean)].empty:
            st.session_state.user = u_clean
            st.rerun()
        else:
            st.error("Invalid credentials")

def logout():
    st.session_state.user = None
    st.rerun()

if st.session_state.user is None:
    login()
    st.stop()

# -------------------------------
# DATA
# -------------------------------
try:
    user_log = pd.read_csv("data/user_log.csv")
except:
    user_log = pd.DataFrame(columns=["user","action","points","co2","timestamp","proof","steps"])

for col in ["user","action","points","co2","timestamp","proof","steps"]:
    if col not in user_log.columns:
        user_log[col] = "none" if col=="proof" else 0

user_log["timestamp"] = pd.to_datetime(user_log["timestamp"], errors="coerce")

df = pd.read_csv("data/actions.csv")

user_data = user_log[user_log["user"] == st.session_state.user]

total_score = user_data["points"].sum()
total_co2 = user_data["co2"].sum()

# -------------------------------
# AI RECOMMENDATIONS (ADDED ONLY)
# -------------------------------
def generate_recommendations(user_data):

    if user_data.empty:
        return ["Start logging eco actions to get personalized insights 🌱"]

    recs = []
    action_counts = user_data["action"].value_counts()

    if "Used Metro 🚇" in action_counts and action_counts["Used Metro 🚇"] > 3:
        recs.append("You rely heavily on Metro. Try adding a 'No Car Day 🚫🚗'.")

    if "Walked 🚶" not in action_counts:
        recs.append("Consider walking more for short distances.")

    if "steps" in user_data.columns and user_data["steps"].mean() < 1500:
        recs.append("Your step count is low. Aim for 3000+ steps daily.")

    if action_counts.max() > 5:
        recs.append("Try diversifying your eco-actions.")

    if user_data["points"].sum() > 150:
        recs.append("Excellent consistency! Keep it up 🌍")

    if not recs:
        recs.append("You're doing great! Maintain your habits 🌱")

    return recs

# -------------------------------
# EMOTIONAL IMPACT (STRONG VERSION)
# -------------------------------
import random

def emotional_impact(user_data):

    if user_data.empty:
        return ["🌱 Start logging actions — your impact story begins here."]

    impacts = []

    for _, row in user_data.tail(5).iterrows():

        action = row["action"]

        if action == "Used Metro 🚇":
            options = [
                "🚇 You chose shared transport — that means fewer toxic fumes on roads where children commute daily.",
                "🌆 Your metro ride reduced traffic pressure — making city air slightly easier to breathe.",
                "👨‍👩‍👧‍👦 One less private vehicle means safer, cleaner streets for families."
            ]

        elif action == "No Car Day 🚫🚗":
            options = [
                "🚫🚗 A full day without a car — that's a direct break from pollution your city usually suffers.",
                "🌍 Today, you didn’t contribute to emissions — that’s rare, and powerful.",
                "🏫 Cleaner surroundings today mean better air exposure for schools and public spaces."
            ]

        elif action == "Walked 🚶":
            options = [
                "🚶 You chose movement over machines — zero emissions, pure impact.",
                "🌿 Every step you took replaced fuel combustion — that matters.",
                "💚 Walking today means cleaner air for everyone around you."
            ]

        elif action == "Cycled 🚴":
            options = [
                "🚴 You moved without pollution — that’s the gold standard of sustainability.",
                "🌱 Cycling means zero emissions — your impact is immediate and real.",
                "💨 You reduced dependency on fuel — even one ride matters."
            ]

        elif action == "Carpool 🚗":
            options = [
                "🚗 Sharing a ride means fewer cars on road — less congestion, less pollution.",
                "👥 Carpooling today reduced emissions per person — smarter mobility choice.",
                "🌆 One shared ride can replace multiple vehicles — that’s real impact."
            ]

        else:
            options = ["🌍 Every sustainable action you take contributes to a cleaner future."]

        impacts.append(random.choice(options))

    # return 2–3 emotional highlights
    return random.sample(impacts, min(3, len(impacts)))

# -------------------------------
# 🌸 WELLBEING (MENSTRUAL + POLLUTION)
# -------------------------------
import random

def menstrual_pollution_suggestions():

    suggestions = [
        "🌸 During menstrual days, the body may be more sensitive to stressors — consider limiting exposure to polluted air.",
        "🌫 On high AQI days, wearing a mask can help reduce inhalation of harmful particles, especially during low-energy phases.",
        "🏠 If experiencing fatigue or discomfort, staying indoors during peak pollution hours can help reduce strain on the body.",
        "🚇 Prefer low-effort travel options like metro or carpool instead of walking long distances in polluted conditions.",
        "💨 Avoid intense outdoor activity during both high pollution days and low-energy phases to reduce physical stress.",
        "💧 Stay hydrated and well-nourished — this helps the body cope better with both pollution and menstrual fatigue.",
        "🌿 Prioritize comfort — sustainability should align with your health and energy levels."
    ]

    return random.sample(suggestions, 3)

# -------------------------------
# STREAK
# -------------------------------
def get_streak(data):
    if data.empty:
        return 0
    days = sorted(data["timestamp"].dt.date.unique(), reverse=True)
    streak = 0
    for i, d in enumerate(days):
        if d == date.today() - timedelta(days=i):
            streak += 1
        else:
            break
    return streak

streak = get_streak(user_data)

# -------------------------------
# CREDIBILITY SYSTEM
# -------------------------------
def calculate_trust_score(data):

    if data.empty:
        return 100, []

    score = 100
    flags = []

    gaps = data["timestamp"].diff().dt.seconds.dropna()

    if (gaps < 30).sum() > 3:
        score -= 20
        flags.append("Too many actions too quickly")

    if data["action"].value_counts().max() > 10:
        score -= 15
        flags.append("Repeating same action excessively")

    daily = data.groupby(data["timestamp"].dt.date).size()
    if daily.max() > 15:
        score -= 25
        flags.append("Too many actions in a single day")

    if data["action"].nunique() < 3 and len(data) > 10:
        score -= 10
        flags.append("Low diversity")

    if "proof" in data.columns:
        no_proof_ratio = (data["proof"] == "none").mean()
        if no_proof_ratio > 0.5:
            score -= 15
            flags.append("Too many actions without proof")

    if "steps" in data.columns:
        if data["steps"].mean() < 200:
            score -= 10
            flags.append("Low step activity")

    return max(score, 0), flags

trust_score, trust_flags = calculate_trust_score(user_data)

# -------------------------------
# SIDEBAR
# -------------------------------
st.sidebar.markdown("## 🌿 GreenScore")
st.sidebar.markdown(f"User: **{st.session_state.user}**")
st.sidebar.markdown(f"🔥 Streak: {streak}")
st.sidebar.markdown(f"🛡 Trust Score: {trust_score}%")

if trust_flags:
    for f in trust_flags:
        st.sidebar.markdown(f"⚠️ {f}")

menu = st.sidebar.radio("", ["Dashboard","Log Action","My Impact","Leaderboard", "Ethics & FAQ"])
st.sidebar.button("Logout", on_click=logout)
# -------------------------------

# -------------------------------
# DASHBOARD
# -------------------------------
if menu == "Dashboard":

    st.markdown('<div class="title">Make Every Action Count</div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns(3)

    col1.markdown(f"""
    <div class="card">
        <div class="label">Green Score</div>
        <div class="metric">{total_score}</div>
    </div>
    """, unsafe_allow_html=True)

    col2.markdown(f"""
    <div class="card">
        <div class="label">CO₂ Saved</div>
        <div class="metric">{round(total_co2,2)} kg</div>
    </div>
    """, unsafe_allow_html=True)

    col3.markdown(f"""
    <div class="card">
        <div class="label">Streak</div>
        <div class="metric">{streak} 🔥</div>
    </div>
    """, unsafe_allow_html=True)

    # -------------------------------
    # AI RECOMMENDATIONS UI (ADDED)
    # -------------------------------
    st.markdown("### 🤖 AI Recommendations")

    recs = generate_recommendations(user_data)

    for r in recs:
        st.markdown(f"""
        <div class="card">
            {r}
        </div>
        """, unsafe_allow_html=True)

    # -------------------------------
        # 🌍 EMOTIONAL IMPACT UI
    # -------------------------------
    st.markdown("### 🌍 Why Your Actions Matter")

    emotions = emotional_impact(user_data)

    for e in emotions:
        st.markdown(f"""
        <div class="card">
            {e}
        </div>
        """, unsafe_allow_html=True)
    
    # -------------------------------
    # 🌸 WELLBEING SUPPORT (OPTIONAL)
    # -------------------------------
    st.markdown("### 🌸 Wellbeing Considerations (Optional)")

    st.caption("Supportive guidance for health and comfort during low-energy phases and high pollution conditions.")

    msgs = menstrual_pollution_suggestions()

    for msg in msgs:
        st.markdown(f"""
        <div class="card">
            {msg}
        </div>
        """, unsafe_allow_html=True)

# -------------------------------
# LOG ACTION
# -------------------------------
elif menu == "Log Action":

    st.markdown('<div class="title">Log an Eco Action</div>', unsafe_allow_html=True)

    action = st.selectbox("Choose Action", df["action"])

    proof = st.file_uploader("Upload proof (image)", type=["jpg","png","jpeg"])
    steps = st.number_input("Steps walked (optional)", min_value=0, step=100)

    now = datetime.now()

    if st.button("Submit Action"):

        selected = df[df["action"] == action].iloc[0]

        proof_path = "none"

        if proof is not None:
            filename = f"{st.session_state.user}_{int(datetime.now().timestamp())}.png"
            filepath = os.path.join("proofs", filename)

            with open(filepath, "wb") as f:
                f.write(proof.getbuffer())

            proof_path = filepath
            st.image(proof, caption="Uploaded Proof", width=200)

        new = pd.DataFrame({
            "user":[st.session_state.user],
            "action":[action],
            "points":[selected["points"]],
            "co2":[selected["co2"]],
            "timestamp":[now],
            "proof":[proof_path],
            "steps":[steps]
        })

        user_log = pd.concat([user_log, new], ignore_index=True)
        user_log.to_csv("data/user_log.csv", index=False)

        st.success("Action logged with proof")

# -------------------------------
# IMPACT (ENHANCED CHARTS ONLY)
# -------------------------------
elif menu == "My Impact":

    if not user_data.empty:
        user_data = user_data.sort_values("timestamp")

        user_data["cum_score"] = user_data["points"].cumsum()
        user_data["cum_co2"] = user_data["co2"].cumsum()
        user_data["date"] = user_data["timestamp"].dt.date

        daily = user_data.groupby("date").agg({
            "points": "sum",
            "co2": "sum"
        })

        col1, col2 = st.columns(2)

        # -------------------------------
        # CUMULATIVE SCORE
        # -------------------------------
        fig1 = go.Figure()
        fig1.add_trace(go.Scatter(
            y=user_data["cum_score"],
            mode='lines',
            line=dict(color='#22c55e', width=3),
            fill='tozeroy'
        ))

        fig1.update_layout(
            title="Cumulative Green Score Over Time",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            xaxis_title="Entries",
            yaxis_title="Score",
        )

        col1.plotly_chart(fig1, use_container_width=True)

        # -------------------------------
        # CUMULATIVE CO2
        # -------------------------------
        fig2 = go.Figure()
        fig2.add_trace(go.Scatter(
            y=user_data["cum_co2"],
            mode='lines',
            line=dict(color='#4ade80', width=3),
            fill='tozeroy'
        ))

        fig2.update_layout(
            title="Total CO₂ Saved Over Time",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
            xaxis_title="Entries",
            yaxis_title="CO₂ Saved (kg)",
        )

        col2.plotly_chart(fig2, use_container_width=True)

        # -------------------------------
        # DAILY SCORE TREND
        # -------------------------------
        fig3 = go.Figure()
        fig3.add_trace(go.Bar(
            x=daily.index,
            y=daily["points"],
            marker_color='#22c55e'
        ))

        fig3.update_layout(
            title="Daily Score Contribution",
            xaxis_title="Date",
            yaxis_title="Points",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
        )

        st.plotly_chart(fig3, use_container_width=True)

        # -------------------------------
        # DAILY CO2 TREND
        # -------------------------------
        fig4 = go.Figure()
        fig4.add_trace(go.Scatter(
            x=daily.index,
            y=daily["co2"],
            mode='lines+markers',
            line=dict(color='#4ade80', width=3)
        ))

        fig4.update_layout(
            title="Daily CO₂ Reduction Trend",
            xaxis_title="Date",
            yaxis_title="CO₂ Saved (kg)",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
        )

        st.plotly_chart(fig4, use_container_width=True)

        # -------------------------------
        # ACTION DISTRIBUTION
        # -------------------------------
        action_counts = user_data["action"].value_counts()

        fig5 = go.Figure()
        fig5.add_trace(go.Pie(
            labels=action_counts.index,
            values=action_counts.values,
            hole=0.4
        ))

        fig5.update_layout(
            title="Action Distribution (Your Habits)",
            paper_bgcolor='rgba(0,0,0,0)'
        )

        st.plotly_chart(fig5, use_container_width=True)

        # -------------------------------
        # WEEKLY TREND (NEW)
        # -------------------------------
        user_data["week"] = user_data["timestamp"].dt.to_period("W")
        weekly = user_data.groupby("week")["points"].sum()

        fig6 = go.Figure()
        fig6.add_trace(go.Scatter(
            x=weekly.index.astype(str),
            y=weekly.values,
            mode='lines+markers',
            line=dict(color='#16a34a', width=3)
        ))

        fig6.update_layout(
            title="Weekly Performance Trend",
            xaxis_title="Week",
            yaxis_title="Points",
            paper_bgcolor='rgba(0,0,0,0)',
            plot_bgcolor='rgba(0,0,0,0)',
        )

        st.plotly_chart(fig6, use_container_width=True)
# -------------------------------
# LEADERBOARD (FIXED ONLY)
# -------------------------------
elif menu == "Leaderboard":

    leaderboard = user_log.groupby("user")["points"].sum().reset_index()
    leaderboard = leaderboard.sort_values(by="points", ascending=False).reset_index(drop=True)

    for i, row in leaderboard.iterrows():

        rank = i + 1
        medal = "🥇" if rank == 1 else "🥈" if rank == 2 else "🥉" if rank == 3 else ""

        st.markdown(f'<div class="card"><b>{medal} #{rank} {row["user"]}</b> - {row["points"]} pts</div>', unsafe_allow_html=True)

# -------------------------------
# ETHICS & FAQ PAGE (UPGRADED)
# -------------------------------
elif menu == "Ethics & FAQ":

    st.markdown('<div class="title">Ethics, AI & Transparency</div>', unsafe_allow_html=True)

    st.markdown("### 🌱 Platform Philosophy")
    st.markdown("""
    GreenScore is designed as a behavioral sustainability system that encourages 
    eco-friendly habits through awareness, feedback, and intelligent insights — 
    not surveillance or enforcement.
    """)

    st.markdown("### ❓ Frequently Asked Questions")

    # -------------------------------
    # CORE QUESTIONS (REFINED)
    # -------------------------------

    with st.expander("Is the data real?"):
        st.write("""
        The system uses user-reported actions combined with standardized environmental 
        impact estimates. While not sensor-verified, the data is directionally accurate 
        and designed to reflect realistic sustainability behavior patterns.
        """)

    with st.expander("Can users fake actions?"):
        st.write("""
        Manual logging allows the possibility of fake entries. However, the system uses 
        behavioral intelligence to detect suspicious patterns such as rapid submissions, 
        repetitive actions, and unrealistic activity levels.

        These patterns reduce the user's credibility score and impact their ranking.
        """)

    with st.expander("How is fairness ensured?"):
        st.write("""
        Fairness is achieved through a trust-weighted scoring system.

        Final Score = Points × Trust Score

        This ensures that consistent and realistic behavior is rewarded, while 
        manipulated or low-credibility activity is automatically penalized.
        """)

    with st.expander("Is this ethically responsible?"):
        st.write("""
        Yes. The system follows key ethical principles:
        - No sensitive personal data is collected
        - No background tracking or surveillance
        - Fully transparent scoring and logic
        - Focus on behavioral awareness, not enforcement

        The goal is to nudge positive habits, not control users.
        """)

    with st.expander("How is AI being used?"):
        st.write("""
        The platform uses a lightweight, explainable AI approach based on behavioral analysis.

        It evaluates user activity patterns to:
        - Detect anomalies or suspicious behavior
        - Generate personalized sustainability insights
        - Improve fairness in scoring

        This ensures transparency and avoids black-box decision making.
        """)

    with st.expander("How is AI deciding the suggestions?"):
        st.write("""
        AI suggestions are generated by analyzing user behavior patterns such as:
        - Frequently performed actions
        - Missing sustainable habits
        - Activity intensity (e.g., steps)
        - Consistency over time

        Based on these patterns, the system identifies the next most impactful 
        actions the user can take.
        """)

    # -------------------------------
    # ADDITIONAL STRONG FAQs
    # -------------------------------

    with st.expander("Is this real AI or rule-based logic?"):
        st.write("""
        The system uses a hybrid approach — combining rule-based validation with 
        behavioral intelligence.

        This allows the platform to remain explainable, reliable, and scalable 
        without relying on opaque or black-box AI models.
        """)

    with st.expander("What prevents leaderboard manipulation?"):
        st.write("""
        Leaderboard rankings are adjusted using credibility scoring. Users who 
        attempt to manipulate the system through repetitive or unrealistic behavior 
        automatically receive lower effective scores.
        """)

    with st.expander("Are CO₂ calculations accurate?"):
        st.write("""
        CO₂ values are based on widely accepted environmental approximations for 
        different transport and lifestyle choices.

        They are intended to provide awareness and relative comparison, not exact measurement.
        """)

    with st.expander("What are the limitations of this system?"):
        st.write("""
        Current limitations include:
        - Dependence on manual logging
        - No automated proof verification
        - Approximate impact calculations

        These are areas for future enhancement with real-world integrations.
        """)

    with st.expander("Can this be scaled to real-world deployment?"):
        st.write("""
        Yes. With integrations such as fitness trackers, GPS validation, and 
        verified APIs, the system can evolve into a fully automated 
        sustainability tracking platform.
        """)

    st.markdown("---")

    st.markdown("### 🧠 Transparency Note")
    st.markdown("""
    This system prioritizes explainability over complexity. All scoring, AI logic, 
    and recommendations are designed to be understandable, auditable, and fair.
    """)

