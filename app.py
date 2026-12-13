
import streamlit as st
import pandas as pd
import joblib
import plotly.express as px
import plotly.graph_objects as go

from fpdf import FPDF
from datetime import datetime
from pathlib import Path
from time import perf_counter


# Page Configuration

st.set_page_config(
    page_title="CloudOpt | AI Cloud Cost Optimizer",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE = Path(__file__).resolve().parent

NAVY = "#14263C"
TEAL = "#087F83"
BLUE = "#4775AC"


# Custom CSS

st.markdown("""
<style>

.stApp {
    background-color: #F3F6FA;
    color: #14263C;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1600px;
}

[data-testid="stHeader"] {
    background: #F3F6FA;
}

[data-testid="stSidebar"] {
    background-color: #E9EFF6;
    border-right: 1px solid #D5DFEA;
}

.stApp h1,
.stApp h2,
.stApp h3 {
    color: #14263C;
}

.brand {
    font-size: 28px;
    font-weight: 800;
    color: #14263C;
}

.brand-sub {
    color: #087F83;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
    margin-bottom: 20px;
}

.hero {
    background: linear-gradient(
        110deg, #14263C, #234563
    );
    padding: 28px;
    border-radius: 12px;
    margin-bottom: 15px;
}

.eyebrow {
    color: #9CDED9;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
}

.hero-title {
    color: #FFFFFF;
    font-size: 34px;
    font-weight: 750;
    margin-top: 6px;
}

.hero-sub {
    color: #D6E2F0;
    font-size: 14px;
    margin-top: 5px;
}

.kpi {
    background: #FFFFFF;
    padding: 20px;
    border-radius: 10px;
    border: 1px solid #DCE5EF;
    border-top: 4px solid #087F83;
    min-height: 125px;
    box-shadow: 0px 3px 10px #14263C08;
}

.kpi-label {
    color: #64748B;
    font-size: 12px;
    font-weight: 600;
    text-transform: uppercase;
}

.kpi-value {
    color: #14263C;
    font-size: 30px;
    font-weight: 750;
    margin-top: 8px;
    margin-bottom: 5px;
}

.kpi-note {
    color: #64748B;
    font-size: 12px;
}

[data-testid="stVerticalBlockBorderWrapper"] {
    background: #FFFFFF;
    border-radius: 12px;
}

[data-baseweb="tab-list"] {
    gap: 20px;
}

[data-baseweb="tab"] {
    font-size: 15px;
    font-weight: 600;
    color: #14263C;
}

.stDownloadButton button {
    background-color: #087F83;
    color: white;
    border: none;
    border-radius: 8px;
    padding: 10px 20px;
}

.footer {
    color: #64748B;
    font-size: 12px;
    text-align: center;
    padding: 20px;
}

</style>
""", unsafe_allow_html=True)


# Load Machine Learning Models

@st.cache_resource
def load_models():
    cost_model = joblib.load(
        BASE / "model" / "cost_model.pkl"
    )

    anomaly_model = joblib.load(
        BASE / "model" / "anomaly_model.pkl"
    )

    return cost_model, anomaly_model


try:
    model, anomaly_model = load_models()

except Exception as e:
    st.error(f"Model loading failed: {e}")
    st.stop()


# Sidebar

with st.sidebar:

    st.markdown(
        '<div class="brand">CloudOpt</div>'
        '<div class="brand-sub">'
        'COST INTELLIGENCE / V2.1'
        '</div>',
        unsafe_allow_html=True
    )

    st.caption("Cloud Resource Configuration")

    provider = st.selectbox(
        "Cloud Provider",
        ["AWS", "Microsoft Azure", "Google Cloud"]
    )

    region = st.selectbox(
        "Region",
        [
            "Asia South (Mumbai)",
            "US East",
            "Europe West"
        ]
    )

    st.caption(
        "Provider and region are scenario labels."
    )

    st.divider()

    st.subheader("Resource Utilization")

    cpu = st.slider(
        "CPU Utilization (%)",
        0, 100, 50
    )

    memory = st.slider(
        "Memory Utilization (%)",
        0, 100, 50
    )

    storage = st.slider(
        "Storage (GB)",
        100, 1000, 500
    )

    network = st.slider(
        "Network Traffic (GB)",
        100, 2500, 1000
    )

    autoscaling = st.selectbox(
        "Auto Scaling",
        ["Enabled", "Disabled"]
    )

    auto = 1 if autoscaling == "Enabled" else 0

    st.divider()

    saving_rate = st.slider(
        "Assumed Savings (%)",
        0, 50, 20
    )

    st.caption(
        "Savings percentage is a planning assumption."
    )

    st.divider()

    st.caption("Machine Learning Models Active")


# Prepare Model Input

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


# Cloud Cost Prediction

start_time = perf_counter()

try:
    prediction = float(
        model.predict(input_data)[0]
    )

    result = int(
        anomaly_model.predict(input_data)[0]
    )

except Exception as e:
    st.error(f"Prediction failed: {e}")
    st.stop()

prediction_time = (
    perf_counter() - start_time
) * 1000

saving = prediction * saving_rate / 100

optimized_cost = prediction - saving

now = datetime.now()


# Optimization Rules

checks = [
    (
        "CPU",
        cpu > 80,
        20,
        "Review workload and right-size compute instances."
    ),
    (
        "Memory",
        memory > 80,
        15,
        "Optimize memory-intensive applications."
    ),
    (
        "Storage",
        storage > 800,
        20,
        "Archive unused data and review cold storage options."
    ),
    (
        "Network",
        network > 1500,
        15,
        "Review CDN, compression and data transfer patterns."
    ),
    (
        "Auto Scaling",
        auto == 0,
        20,
        "Evaluate enabling auto scaling."
    )
]

score = 100 - sum(
    penalty
    for name, flagged, penalty, action in checks
    if flagged
)

recommendations = [
    action
    for name, flagged, penalty, action in checks
    if flagged
]

if score >= 80:
    risk = "Low"
    health = "Excellent"

elif score >= 60:
    risk = "Medium"
    health = "Good"

else:
    risk = "High"
    health = "Needs Optimization"

if score < 60:
    recommendations.append(
        "Perform a complete infrastructure optimization review."
    )

anomaly_status = (
    "Abnormal Usage"
    if result == -1
    else "Normal Usage"
)


# Helper Functions

def money(value):
    return f"₹{value:,.0f}"


# Corrected KPI Card HTML

def kpi(label, value, note):

    st.markdown(
        f'<div class="kpi">'
        f'<div class="kpi-label">{label}</div>'
        f'<div class="kpi-value">{value}</div>'
        f'<div class="kpi-note">{note}</div>'
        f'</div>',
        unsafe_allow_html=True
    )


# Chart Styling

def style_chart(fig, height=300):

    fig.update_layout(
        template="plotly_white",
        height=height,
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font=dict(
            family="Arial",
            color=NAVY,
            size=12
        ),
        margin=dict(
            l=20,
            r=20,
            t=20,
            b=20
        )
    )

    fig.update_yaxes(
        gridcolor="#E7EDF4"
    )

    return fig


# Corrected Dashboard Header

st.markdown(
    '<div class="hero">'
    '<div class="eyebrow">'
    'FINOPS / RESOURCE ANALYTICS'
    '</div>'
    '<div class="hero-title">'
    'AI Cloud Cost Optimizer'
    '</div>'
    '<div class="hero-sub">'
    'Cloud expenditure analysis, cost prediction '
    'and infrastructure optimization.'
    '</div>'
    '</div>',
    unsafe_allow_html=True
)

st.caption(
    f"Scenario: {provider} | {region} | "
    f"Updated: {now.strftime('%d %b %Y, %I:%M %p')}"
)


# Main KPI Cards

col1, col2, col3, col4 = st.columns(4)

with col1:
    kpi(
        "Predicted Monthly Cost",
        money(prediction),
        "Random Forest Estimate"
    )

with col2:
    kpi(
        "Potential Savings",
        money(saving),
        f"{saving_rate}% Assumed Reduction"
    )

with col3:
    kpi(
        "Target Monthly Cost",
        money(optimized_cost),
        "After Assumed Savings"
    )

with col4:
    kpi(
        "Optimization Score",
        f"{score}/100",
        f"{risk} Risk | Rule-based"
    )

st.write("")


# Dashboard Navigation

tab1, tab2, tab3, tab4, tab5 = st.tabs([
    "Overview",
    "Resource Analysis",
    "Optimization",
    "Model Performance",
    "Reports"
])


# TAB 1 - OVERVIEW

with tab1:

    left, right = st.columns([1.6, 1])

    with left:

        with st.container(border=True):

            st.subheader("Monthly Cost Comparison")

            cost_df = pd.DataFrame({
                "Category": [
                    "Predicted Cost",
                    "Target Cost"
                ],
                "Cost": [
                    prediction,
                    optimized_cost
                ]
            })

            fig = px.bar(
                cost_df,
                x="Category",
                y="Cost",
                color="Category",
                color_discrete_sequence=[
                    BLUE,
                    TEAL
                ],
                text_auto=",.0f"
            )

            fig.update_layout(
                showlegend=False
            )

            fig.update_xaxes(title=None)

            fig.update_yaxes(
                title="Monthly Cost (INR)",
                tickprefix="₹"
            )

            st.plotly_chart(
                style_chart(fig, 300),
                width="stretch"
            )

    with right:

        with st.container(border=True):

            st.subheader(
                "Infrastructure Assessment"
            )

            if result == -1:
                st.warning(
                    "Abnormal resource usage detected"
                )
            else:
                st.success(
                    "Resource usage classified as normal"
                )

            st.write(f"**Risk Level:** {risk}")

            st.write(f"**Cloud Health:** {health}")

            st.write("**Optimization Score**")

            st.progress(score / 100)

            st.caption(f"{score}/100")

            st.write(
                f"**Recommended Actions:** "
                f"{len(recommendations)}"
            )


    # Six Month Cost Scenario

    with st.container(border=True):

        st.subheader("Six-Month Cost Scenario")

        months = [
            p.strftime("%b %Y")
            for p in pd.period_range(
                now.strftime("%Y-%m"),
                periods=6,
                freq="M"
            )
        ]

        forecast = [
            prediction * (
                1 - (saving_rate / 100) * i / 5
            )
            for i in range(6)
        ]

        forecast_df = pd.DataFrame({
            "Month": months,
            "Illustrative Cost": forecast
        })

        fig = px.line(
            forecast_df,
            x="Month",
            y="Illustrative Cost",
            markers=True,
            color_discrete_sequence=[TEAL]
        )

        fig.update_traces(
            line=dict(width=3)
        )

        fig.add_hline(
            y=prediction,
            line_dash="dot",
            line_color=BLUE
        )

        fig.update_yaxes(
            tickprefix="₹",
            title="Monthly Cost (INR)"
        )

        st.plotly_chart(
            style_chart(fig, 280),
            width="stretch"
        )

        st.caption(
            "Illustrative savings scenario, "
            "not a trained time-series forecast."
        )


# TAB 2 - RESOURCE ANALYSIS

with tab2:

    left, right = st.columns(2)

    with left:

        with st.container(border=True):

            st.subheader("Compute Utilization")

            fig = go.Figure(
                go.Bar(
                    x=[cpu, memory],
                    y=["CPU", "Memory"],
                    orientation="h",
                    marker_color=[TEAL, BLUE],
                    text=[
                        f"{cpu}%",
                        f"{memory}%"
                    ],
                    textposition="auto"
                )
            )

            fig.update_xaxes(
                range=[0, 105],
                ticksuffix="%"
            )

            fig.add_vline(
                x=80,
                line_dash="dot",
                line_color="#D97706"
            )

            st.plotly_chart(
                style_chart(fig, 250),
                width="stretch"
            )

    with right:

        with st.container(border=True):

            st.subheader(
                "Storage and Network Usage"
            )

            fig = go.Figure(
                go.Bar(
                    x=[storage, network],
                    y=["Storage", "Network"],
                    orientation="h",
                    marker_color=[BLUE, TEAL],
                    text=[
                        f"{storage} GB",
                        f"{network} GB"
                    ],
                    textposition="auto"
                )
            )

            fig.update_xaxes(title="GB")

            st.plotly_chart(
                style_chart(fig, 250),
                width="stretch"
            )


    # Anomaly Detection

    with st.container(border=True):

        st.subheader("Anomaly Detection")

        if result == -1:

            st.error(
                "Isolation Forest detected an unusual "
                "resource combination."
            )

        else:

            st.success(
                "Isolation Forest classified the "
                "resource combination as normal."
            )

        observations = []

        if cpu > 80:
            observations.append(
                "CPU utilization exceeds 80%."
            )

        if memory > 80:
            observations.append(
                "Memory utilization exceeds 80%."
            )

        if storage > 850:
            observations.append(
                "Storage exceeds 850 GB."
            )

        if network > 1700:
            observations.append(
                "Network traffic exceeds 1700 GB."
            )

        st.write("**Threshold Observations**")

        if observations:

            for item in observations:
                st.write(f"- {item}")

        else:

            st.write(
                "No configured anomaly thresholds exceeded."
            )

        st.caption(
            "Threshold observations provide additional "
            "context, not the model's internal explanation."
        )


    # Infrastructure Inventory

    with st.container(border=True):

        st.subheader(
            "Example Infrastructure Inventory"
        )

        inventory = {
            "AWS": (12, 3),
            "Microsoft Azure": (9, 2),
            "Google Cloud": (15, 4)
        }

        running, idle = inventory[provider]

        a, b = st.columns(2)

        a.metric(
            "Example Running Instances",
            running
        )

        b.metric(
            "Example Idle Instances",
            idle
        )

        st.caption(
            "Demonstration inventory only. "
            "No live cloud API is connected."
        )


# TAB 3 - OPTIMIZATION

with tab3:

    with st.container(border=True):

        st.subheader("Resource Optimization Analysis")

        rows = []

        for name, flagged, penalty, action in checks:

            rows.append({
                "Resource": name,
                "Status": (
                    "Review Required"
                    if flagged
                    else "Within Threshold"
                ),
                "Score Deduction": (
                    penalty if flagged else 0
                ),
                "Recommended Action": (
                    action
                    if flagged
                    else "No action flagged"
                )
            })

        st.dataframe(
            pd.DataFrame(rows),
            hide_index=True,
            width="stretch"
        )

    with st.container(border=True):

        st.subheader("Recommended Actions")

        if recommendations:

            for index, action in enumerate(
                recommendations, start=1
            ):

                st.warning(
                    f"{index}. {action}"
                )

        else:

            st.success(
                "No optimization actions flagged "
                "by the configured rules."
            )

    with st.container(border=True):

        st.subheader("Savings Analysis")

        a, b, c = st.columns(3)

        a.metric(
            "Baseline Monthly Cost",
            money(prediction)
        )

        b.metric(
            "Potential Monthly Savings",
            money(saving)
        )

        c.metric(
            "Potential Annual Savings",
            money(saving * 12)
        )

        st.caption(
            "Annual savings assume the same monthly "
            "cost and savings rate for 12 months."
        )

    with st.container(border=True):

        st.subheader("Optimization Checklist")

        for index, item in enumerate(checks):

            name, flagged, penalty, action = item

            st.checkbox(
                f"{name} within configured policy",
                value=not flagged,
                disabled=True,
                key=f"check_{index}_{flagged}"
            )


# TAB 4 - MODEL PERFORMANCE

with tab4:

    st.subheader("Machine Learning Performance")

    a, b, c = st.columns(3)

    a.metric(
        "Active ML Models",
        "2"
    )

    b.metric(
        "Inference Time",
        f"{prediction_time:.2f} ms"
    )

    c.metric(
        "Input Features",
        "5"
    )

    with st.container(border=True):

        st.subheader("Historical Model Evaluation")

        a, b = st.columns(2)

        a.metric(
            "Reported R² Score",
            "0.9698"
        )

        b.metric(
            "Reported MAE",
            "₹2,858"
        )

        st.caption(
            "Historical evaluation values from the original "
            "project. These are not recalculated here. "
            "R² is not prediction accuracy."
        )

    with st.container(border=True):

        st.subheader("Model Architecture")

        model_details = pd.DataFrame({
            "Component": [
                "Random Forest Regressor",
                "Isolation Forest",
                "Rule-Based Engine"
            ],
            "Application": [
                "Cloud cost prediction",
                "Anomaly detection",
                "Optimization recommendations"
            ]
        })

        st.dataframe(
            model_details,
            hide_index=True,
            width="stretch"
        )

        st.subheader("Current Model Input")

        st.dataframe(
            input_data,
            hide_index=True,
            width="stretch"
        )

        st.caption(
            "The saved models use five resource features. "
            "Provider and region are not model inputs."
        )


# PDF Report Generation

def generate_pdf():

    pdf = FPDF()

    pdf.set_auto_page_break(
        auto=True,
        margin=15
    )

    pdf.add_page()

    pdf.set_font(
        "Helvetica", "B", 20
    )

    pdf.set_text_color(
        20, 38, 60
    )

    pdf.cell(
        0, 12,
        "CloudOpt - Cost Assessment",
        new_x="LMARGIN",
        new_y="NEXT"
    )

    pdf.set_font(
        "Helvetica", size=10
    )

    pdf.cell(
        0, 8,
        now.strftime(
            "Generated: %d-%m-%Y %I:%M %p"
        ),
        new_x="LMARGIN",
        new_y="NEXT"
    )

    pdf.ln(5)

    report = [
        ("Provider (Scenario)", provider),
        ("Region (Scenario)", region),
        (
            "Predicted Monthly Cost",
            f"INR {prediction:,.0f}"
        ),
        (
            "Potential Savings",
            f"INR {saving:,.0f}"
        ),
        (
            "Target Monthly Cost",
            f"INR {optimized_cost:,.0f}"
        ),
        (
            "Assumed Savings Rate",
            f"{saving_rate}%"
        ),
        (
            "Optimization Score",
            f"{score}/100"
        ),
        ("Risk Level", risk),
        ("Anomaly Status", anomaly_status),
        ("CPU Usage", f"{cpu}%"),
        ("Memory Usage", f"{memory}%"),
        ("Storage", f"{storage} GB"),
        ("Network", f"{network} GB"),
        ("Auto Scaling", autoscaling)
    ]

    for label, value in report:

        pdf.cell(
            0, 7,
            f"{label}: {value}",
            new_x="LMARGIN",
            new_y="NEXT"
        )

    pdf.ln(5)

    pdf.set_font(
        "Helvetica", "B", 13
    )

    pdf.cell(
        0, 8,
        "Optimization Recommendations",
        new_x="LMARGIN",
        new_y="NEXT"
    )

    pdf.set_font(
        "Helvetica", size=11
    )

    actions = recommendations or [
        "No optimization actions flagged."
    ]

    for action in actions:

        pdf.multi_cell(
            0, 6,
            "- " + action,
            new_x="LMARGIN",
            new_y="NEXT"
        )

    pdf.ln(5)

    pdf.set_font(
        "Helvetica", size=9
    )

    pdf.multi_cell(
        0, 6,
        "Savings are planning assumptions. "
        "This report does not use live cloud billing data.",
        new_x="LMARGIN",
        new_y="NEXT"
    )

    return bytes(pdf.output())


# TAB 5 - REPORTS

with tab5:

    with st.container(border=True):

        st.subheader("Export Cloud Cost Report")

        st.write(
            "Generate a detailed report containing "
            "cost estimates, resource utilization, "
            "risk assessment and recommendations."
        )

        st.download_button(
            label="Download PDF Report",
            data=generate_pdf(),
            file_name="CloudOpt_Report.pdf",
            mime="application/pdf"
        )

    with st.container(border=True):

        st.subheader("Project Information")

        st.write(
            "**Project Name:** AI Cloud Cost Optimizer"
        )

        st.write(
            "**Developed By:** Peeyush Sharma"
        )

        st.write(
            "**Project Type:** AI Engineering Internship"
        )

        st.write(
            "**Version:** 2.1"
        )

        st.write(
            "**Technologies:** Python, Streamlit, "
            "Scikit-learn, Pandas, Plotly, Joblib, FPDF2"
        )


# Dashboard Footer

st.divider()

st.markdown(
    '<div class="footer">'
    'CloudOpt | AI Cloud Cost Optimizer | '
    'Developed by Peeyush Sharma'
    '</div>',
    unsafe_allow_html=True
)
