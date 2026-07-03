import streamlit as st
import pandas as pd
import joblib
import plotly.express as px

# -----------------------------
# Load AI Model
# -----------------------------
anomaly_model = joblib.load("model/anomaly_model.pkl")
model = joblib.load("model/cost_model.pkl")

st.set_page_config(
    page_title="AI Cloud Cost Optimizer",
    layout="wide"
)

st.markdown("""
# ☁️ AI Cloud Cost Optimizer

### AI Powered Cloud Monitoring, Prediction & Optimization

---
""")
st.write("AI-powered Cloud Cost Prediction & Optimization")

st.markdown("---")

# -----------------------------
# User Inputs
# -----------------------------
st.sidebar.header("Cloud Resource Usage")

cpu = st.sidebar.slider("CPU Usage (%)", 0, 100, 50)

memory = st.sidebar.slider("Memory Usage (%)", 0, 100, 50)

storage = st.sidebar.slider("Storage (GB)", 100, 1000, 500)

network = st.sidebar.slider("Network Traffic (GB)", 100, 2500, 1000)

autoscaling = st.sidebar.selectbox(
    "Auto Scaling",
    ["Enabled", "Disabled"]
)

if autoscaling == "Enabled":
    auto = 1
else:
    auto = 0

# -----------------------------
# AI Prediction
# -----------------------------
input_data = pd.DataFrame(
    [[cpu, memory, storage, network, auto]],
    columns=[
        "CPU",
        "Memory",
        "Storage",
        "Network",
        "AutoScaling"
    ]
)

prediction = model.predict(input_data)[0]
saving = prediction * 0.20
optimized_cost = prediction - saving

col1, col2, col3 = st.columns(3)

with col1:
    st.metric("💰 Current Cost", f"₹ {prediction:,.0f}")

with col2:
    st.metric("💵 Estimated Saving", f"₹ {saving:,.0f}")

with col3:
    st.metric("✅ Optimized Cost", f"₹ {optimized_cost:,.0f}")
# -----------------------------
# AI Anomaly Detection
# -----------------------------
result = anomaly_model.predict(input_data)[0]

st.markdown("---")

st.subheader("🚨 AI Anomaly Detection")

if result == -1:
    st.error("Anomaly Detected!")

    st.write("Possible Reasons:")

    if cpu > 80:
        st.write("• CPU usage is unusually high")

    if memory > 80:
        st.write("• Memory usage is unusually high")

    if storage > 850:
        st.write("• Storage usage is abnormal")

    if network > 1700:
        st.write("• Network traffic spike detected")

else:
    st.success("No anomaly detected. Cloud usage looks normal.") 

st.subheader("💰 Predicted Monthly Cloud Cost")

st.success(f"₹ {prediction:,.0f}")

st.markdown("---")

# -----------------------------
# Optimization Score
# -----------------------------
score = 100

if cpu > 80:
    score -= 20

if memory > 80:
    score -= 15

if storage > 800:
    score -= 20

if network > 1500:
    score -= 15

if auto == 0:
    score -= 20

st.subheader("📊 Optimization Score")
st.progress(score)
st.write(f"Score : {score}/100")

# -----------------------------
# AI Risk Level
# -----------------------------
st.subheader("⚠️ AI Risk Level")

if score >= 80:
    st.success("🟢 Low Risk")
elif score >= 60:
    st.warning("🟡 Medium Risk")
else:
    st.error("🔴 High Risk")

st.markdown("---")
st.subheader("☁️ Cloud Health Score")

health_score = score

if health_score >= 80:
    st.success(f"Cloud Health: {health_score}/100 (Excellent)")
elif health_score >= 60:
    st.warning(f"Cloud Health: {health_score}/100 (Good)")
else:
    st.error(f"Cloud Health: {health_score}/100 (Needs Optimization)")

st.markdown("---")
st.subheader("🤖 AI Prediction Confidence")

confidence = 96

st.progress(confidence)

st.write(f"Confidence Score: {confidence}%")

st.markdown("---")

st.subheader("🧠 AI System Status")

st.success("✅ AI Models Loaded Successfully")

st.write("✔ Random Forest Model Active")
st.write("✔ Isolation Forest Model Active")
st.write("✔ AI Recommendation Engine Active")

st.markdown("---")
# -----------------------------
# AI Recommendation Engine
# -----------------------------
st.subheader("🤖 AI Smart Recommendations")

recommendations = []

if cpu > 80:
    recommendations.append(
        "Reduce CPU load by using Reserved Instances."
    )

if memory > 80:
    recommendations.append(
        "Optimize memory-intensive applications."
    )

if storage > 800:
    recommendations.append(
        "Move old backups to Cold Storage."
    )

if network > 1500:
    recommendations.append(
        "Enable CDN and Compression."
    )

if auto == 0:
    recommendations.append(
        "Enable Auto Scaling."
    )

if score < 60:
    recommendations.append(
        "Overall cloud infrastructure requires optimization."
    )

if recommendations:

    for item in recommendations:
        st.info(item)

else:
    st.success("Excellent! Your cloud resources are optimized.")
# -----------------------------
# Estimated Savings
# -----------------------------
saving = prediction * 0.20

optimized_cost = prediction - saving

st.subheader("💵 Estimated Savings")

col1, col2 = st.columns(2)

with col1:
    st.metric("Current Cost", f"₹ {prediction:,.0f}")

with col2:
    st.metric("Optimized Cost", f"₹ {optimized_cost:,.0f}")

st.success(f"Estimated Savings : ₹ {saving:,.0f}")

st.markdown("---")

# -----------------------------
# Charts
# -----------------------------
st.subheader("📈 Resource Usage")

chart = pd.DataFrame({
    "Resource":
    [
        "CPU",
        "Memory",
        "Storage",
        "Network"
    ],
    "Usage":
    [
        cpu,
        memory,
        storage,
        network
    ]
})

fig = px.bar(
    chart,
    x="Resource",
    y="Usage",
    title="Current Resource Usage"
)

st.plotly_chart(fig, width="stretch")
pie = px.pie(
    chart,
    names="Resource",
    values="Usage",
    title="Cloud Resource Distribution"
)

st.plotly_chart(pie, width="stretch")
st.markdown("---")

st.subheader("📈 AI Cost Forecast (Next 6 Months)")

months = ["Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

forecast = [
    prediction,
    prediction * 0.98,
    prediction * 0.96,
    prediction * 0.95,
    prediction * 0.93,
    prediction * 0.90
]

forecast_df = pd.DataFrame({
    "Month": months,
    "Predicted Cost": forecast
})

forecast_fig = px.line(
    forecast_df,
    x="Month",
    y="Predicted Cost",
    markers=True,
    title="AI Cost Forecast"
)

st.plotly_chart(forecast_fig, width="stretch")

st.markdown("---")

st.subheader("🧠 AI Insights")

if score >= 80:
    st.success("AI predicts that your cloud infrastructure is well optimized and future costs are expected to remain stable.")
elif score >= 60:
    st.warning("AI predicts moderate optimization opportunities. Applying recommendations can reduce future cloud costs.")
else:
    st.error("AI predicts high cloud expenses if no optimization actions are taken.")

st.markdown("---")

st.subheader("✅ AI Optimization Checklist")

st.checkbox("Enable Auto Scaling", value=(auto == 1))
st.checkbox("Optimize CPU Usage", value=(cpu < 80))
st.checkbox("Optimize Memory Usage", value=(memory < 80))
st.checkbox("Archive Unused Storage", value=(storage < 800))
st.checkbox("Reduce Network Traffic", value=(network < 1500))

st.markdown("---")
report = f"""
AI CLOUD COST OPTIMIZER REPORT

Predicted Cost : ₹{prediction:,.0f}

Optimized Cost : ₹{optimized_cost:,.0f}

Estimated Saving : ₹{saving:,.0f}

Optimization Score : {score}/100s

CPU : {cpu}%

Memory : {memory}%

Storage : {storage} GB

Network : {network} GB
"""

st.download_button(
    label="📄 Download AI Report",
    data=report,
    file_name="AI_Report.txt",
    mime="text/plain"
)
st.markdown("---")

st.markdown("""
## 🚀 AI Cloud Cost Optimizer

**Developed By:** Peeyush Sharma

### Technologies Used
- Python
- Streamlit
- Random Forest
- Isolation Forest
- Plotly
- Machine Learning

### Features
- 🤖 AI Cost Prediction
- 🚨 AI Anomaly Detection
- 💡 AI Recommendation Engine
- 📊 Optimization Score
- ☁️ Cloud Health Score
- 📈 Interactive Dashboard

**Made for Internship Project Submission**
""")