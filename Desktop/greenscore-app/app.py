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
        url("https://images.unsplash.com/photo-1502082553048-f009c37129b9");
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
        if not users[(users["username"]==u)&(users["password"]==p)].empty:
            st.session_state.user = u
            st.rerun()
        else:
            st.error("Invalid credentials")

def logout():
    st.session_state.user = None
    st.rerun()

if st.session_state.user is None:
    login()
    st.stop()
if st.checkbox("New user? Register here"):

    new_user = st.text_input("New Username")
    new_pass = st.text_input("New Password", type="password")

    if st.button("Register"):
        users = pd.read_csv("data/users.csv")

        if new_user in users["username"].values:
            st.warning("User already exists")
        else:
            new_row = pd.DataFrame({
                "username":[new_user],
                "password":[new_pass]
            })

            users = pd.concat([users, new_row], ignore_index=True)
            users.to_csv("data/users.csv", index=False)

            st.success("User registered! You can now login.")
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

menu = st.sidebar.radio("", ["Dashboard","Log Action","My Impact","Leaderboard"])
st.sidebar.button("Logout", on_click=logout)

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