import streamlit as st
import pandas as pd
import joblib
import numpy as np
import os
import sys

# Ensure workspace root is in python path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.feature_engineering import create_features

# Set page config
st.set_page_config(
    page_title="Telco Churn Advisor Pro",
    page_icon="🔮",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# Custom premium styling - Light Theme Edition
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;700&display=swap');
    
    /* Global Styles */
    html, body, [class*="css"] {
        font-family: 'Outfit', sans-serif;
    }
    
    .stApp {
        background-color: #F8FAFC;
        background-image: 
            radial-gradient(at 10% 20%, rgba(99, 102, 241, 0.05) 0px, transparent 50%),
            radial-gradient(at 90% 80%, rgba(236, 72, 153, 0.05) 0px, transparent 50%);
        background-attachment: fixed;
        color: #1E293B;
    }

    /* Force high contrast and visibility on widget labels */
    div[data-testid="stWidgetLabel"] p, 
    label, 
    .stSelectbox label, 
    .stSlider label, 
    .stNumberInput label {
        color: #1E293B !important;
        font-weight: 500 !important;
    }

    /* Ensure slider labels and bubble values are visible */
    div[data-testid="stSlider"] div {
        color: #1E293B !important;
    }

    /* Styled secondary and primary buttons */
    .stButton > button {
        color: #1E293B !important;
        background-color: #FFFFFF !important;
        border: 1px solid #CBD5E1 !important;
        border-radius: 8px !important;
        font-weight: 600 !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05) !important;
    }
    .stButton > button:hover {
        border-color: #4F46E5 !important;
        color: #4F46E5 !important;
        background-color: #F8FAFC !important;
        box-shadow: 0 4px 12px rgba(79, 70, 229, 0.1) !important;
    }
    
    /* Header and branding */
    .header-container {
        text-align: center;
        padding: 2.2rem 1.5rem;
        background: rgba(255, 255, 255, 0.8);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.6);
        border-radius: 20px;
        margin-top: 0.5rem;
        margin-bottom: 1.8rem;
        box-shadow: 0 8px 32px 0 rgba(148, 163, 184, 0.12);
    }
    
    .main-title {
        font-size: 3rem;
        font-weight: 700;
        letter-spacing: -0.02em;
        background: linear-gradient(135deg, #4F46E5 0%, #EC4899 50%, #D97706 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.5rem;
        filter: drop-shadow(0 0 10px rgba(99, 102, 241, 0.15));
    }
    
    .subtitle {
        font-size: 1.15rem;
        color: #475569;
        font-weight: 300;
        letter-spacing: 0.05em;
    }
    
    /* Glassmorphic card styling */
    .glass-card {
        background: rgba(255, 255, 255, 0.7);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.6);
        border-radius: 16px;
        padding: 1.6rem;
        margin-bottom: 1.25rem;
        box-shadow: 0 8px 32px 0 rgba(148, 163, 184, 0.12);
        transition: transform 0.3s ease, border-color 0.3s ease;
    }
    
    .glass-card:hover {
        border-color: rgba(99, 102, 241, 0.25);
        box-shadow: 0 8px 32px 0 rgba(99, 102, 241, 0.05);
    }
    
    .section-title {
        font-size: 1.25rem;
        font-weight: 600;
        color: #0F172A;
        margin-bottom: 1.1rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
        border-bottom: 1px solid rgba(0, 0, 0, 0.06);
        padding-bottom: 0.6rem;
    }
    
    /* Interactive Risk Gauge Styles */
    .gauge-container {
        position: relative;
        width: 170px;
        height: 170px;
        margin: 0.8rem auto;
        display: flex;
        justify-content: center;
        align-items: center;
    }
    .gauge-svg {
        width: 100%;
        height: 100%;
    }
    .gauge-value {
        transition: stroke-dashoffset 1s cubic-bezier(0.4, 0, 0.2, 1), stroke 1s ease;
    }
    .gauge-text {
        position: absolute;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
    }
    .gauge-val-num {
        font-size: 2.3rem;
        font-weight: 700;
        color: #0F172A;
        line-height: 1;
        font-family: 'Outfit', sans-serif;
    }
    .gauge-label {
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        color: #475569;
        margin-top: 0.25rem;
    }
    
    /* Badge variations */
    .risk-badge {
        display: inline-flex;
        align-items: center;
        padding: 0.4rem 0.9rem;
        border-radius: 50px;
        font-size: 0.8rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 1rem;
        border: 1px solid transparent;
    }
    .risk-badge-low {
        background-color: rgba(16, 185, 129, 0.1);
        color: #059669;
        border-color: rgba(16, 185, 129, 0.2);
        box-shadow: 0 0 10px rgba(16, 185, 129, 0.05);
    }
    .risk-badge-medium {
        background-color: rgba(245, 158, 11, 0.1);
        color: #D97706;
        border-color: rgba(245, 158, 11, 0.2);
        box-shadow: 0 0 10px rgba(245, 158, 11, 0.05);
    }
    .risk-badge-high {
        background-color: rgba(239, 68, 68, 0.1);
        color: #DC2626;
        border-color: rgba(239, 68, 68, 0.2);
        box-shadow: 0 0 10px rgba(239, 68, 68, 0.05);
    }
    
    /* Recommendations & Insights cards */
    .recommendation-card {
        background: rgba(99, 102, 241, 0.04);
        border-left: 4px solid #4F46E5;
        padding: 1rem 1.25rem;
        border-radius: 0 12px 12px 0;
        margin-top: 0.85rem;
        border-top: 1px solid rgba(0, 0, 0, 0.03);
        border-right: 1px solid rgba(0, 0, 0, 0.03);
        border-bottom: 1px solid rgba(0, 0, 0, 0.03);
        transition: transform 0.2s ease;
        color: #334155;
    }
    .recommendation-card:hover {
        transform: translateX(4px);
        background: rgba(99, 102, 241, 0.08);
    }
    
    /* Simulator & Deltas */
    .delta-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.25rem;
        padding: 0.5rem 1rem;
        border-radius: 8px;
        font-weight: 600;
        font-size: 0.9rem;
        border: 1px solid transparent;
        margin: 1rem 0;
    }
    .delta-decrease {
        background-color: rgba(16, 185, 129, 0.1);
        color: #059669;
        border-color: rgba(16, 185, 129, 0.2);
        box-shadow: 0 0 10px rgba(16, 185, 129, 0.05);
    }
    .delta-increase {
        background-color: rgba(239, 68, 68, 0.1);
        color: #DC2626;
        border-color: rgba(239, 68, 68, 0.2);
        box-shadow: 0 0 10px rgba(239, 68, 68, 0.05);
    }
    .delta-none {
        background-color: rgba(107, 114, 128, 0.1);
        color: #475569;
        border-color: rgba(107, 114, 128, 0.2);
    }
    
    /* Styled lists and metrics */
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        background: linear-gradient(135deg, #0F172A 0%, #4F46E5 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    .metric-label {
        font-size: 0.8rem;
        color: #475569;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-bottom: 0.25rem;
    }
    
    /* Streamlit tabs override */
    .stTabs [data-baseweb="tab-list"] {
        gap: 1rem;
        background: rgba(255, 255, 255, 0.8);
        padding: 0.4rem;
        border-radius: 12px;
        border: 1px solid rgba(0, 0, 0, 0.06);
        margin-bottom: 1.8rem;
        box-shadow: 0 4px 20px rgba(148, 163, 184, 0.08);
    }
    .stTabs [data-baseweb="tab"] {
        height: 42px;
        white-space: pre-wrap;
        background-color: transparent;
        border-radius: 8px;
        color: #475569;
        font-weight: 500;
        font-size: 0.95rem;
        border: none;
        padding: 0 1.25rem;
        transition: all 0.2s ease;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: #000000;
        background: rgba(0, 0, 0, 0.02);
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, #4F46E5 0%, #3730A3 100%) !important;
        color: #FFFFFF !important;
        box-shadow: 0 4px 15px rgba(79, 70, 229, 0.2);
    }
    
    /* Table Styling for batch prediction */
    .custom-table {
        width: 100%;
        border-collapse: collapse;
        margin-top: 1rem;
        border-radius: 8px;
        overflow: hidden;
        border: 1px solid rgba(0, 0, 0, 0.06);
    }
    .custom-table th {
        background: rgba(79, 70, 229, 0.08);
        color: #0F172A;
        text-align: left;
        padding: 0.75rem 1rem;
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        border-bottom: 1px solid rgba(0, 0, 0, 0.06);
    }
    .custom-table td {
        padding: 0.75rem 1rem;
        font-size: 0.9rem;
        color: #334155;
        border-bottom: 1px solid rgba(0, 0, 0, 0.05);
        background: rgba(255, 255, 255, 0.5);
    }
    .custom-table tr:hover td {
        background: rgba(79, 70, 229, 0.03);
    }
    
    /* Importance Chart */
    .importance-chart-container {
        display: flex;
        flex-direction: column;
        gap: 0.9rem;
        margin-top: 1rem;
    }
    .importance-bar-wrapper {
        display: flex;
        flex-direction: column;
        gap: 0.25rem;
    }
    .importance-label-row {
        display: flex;
        justify-content: space-between;
        font-size: 0.85rem;
        font-weight: 500;
    }
    .importance-feat-name {
        color: #1E293B;
    }
    .importance-val-num {
        color: #4F46E5;
        font-weight: 600;
    }
    .importance-bar-bg {
        height: 8px;
        background: rgba(0, 0, 0, 0.05);
        border-radius: 4px;
        overflow: hidden;
    }
    .importance-bar-fill {
        height: 100%;
        background: linear-gradient(90deg, #4F46E5 0%, #EC4899 100%);
        border-radius: 4px;
        box-shadow: 0 0 8px rgba(79, 70, 229, 0.2);
    }
    
    /* Background Canvas Fix for Streamlit Component */
    iframe {
        position: fixed !important;
        top: 0 !important;
        left: 0 !important;
        width: 100vw !important;
        height: 100vh !important;
        z-index: -999 !important;
        pointer-events: none !important;
        border: none !important;
        background: transparent !important;
    }
</style>
""", unsafe_allow_html=True)

# 🌌 Render the Background Particle Canvas Component - Light themed particles
st.components.v1.html(
    """
    <style>
        body {
            margin: 0;
            overflow: hidden;
            background: transparent;
        }
        #particle-canvas {
            position: fixed;
            top: 0;
            left: 0;
            width: 100vw;
            height: 100vh;
            z-index: -1;
            pointer-events: none;
        }
    </style>
    <canvas id="particle-canvas"></canvas>
    <script>
        const canvas = document.getElementById('particle-canvas');
        const ctx = canvas.getContext('2d');
        canvas.width = window.innerWidth;
        canvas.height = window.innerHeight;
        
        const particles = [];
        const particleCount = 50;
        
        class Particle {
            constructor() {
                this.x = Math.random() * canvas.width;
                this.y = Math.random() * canvas.height;
                this.vx = (Math.random() - 0.5) * 0.4;
                this.vy = (Math.random() - 0.5) * 0.4;
                this.radius = Math.random() * 2 + 0.8;
            }
            update() {
                this.x += this.vx;
                this.y += this.vy;
                if (this.x < 0 || this.x > canvas.width) this.vx *= -1;
                if (this.y < 0 || this.y > canvas.height) this.vy *= -1;
            }
            draw() {
                ctx.beginPath();
                ctx.arc(this.x, this.y, this.radius, 0, Math.PI * 2);
                ctx.fillStyle = 'rgba(79, 70, 229, 0.18)';
                ctx.fill();
            }
        }
        
        for (let i = 0; i < particleCount; i++) {
            particles.push(new Particle());
        }
        
        function animate() {
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            for (let i = 0; i < particles.length; i++) {
                particles[i].update();
                particles[i].draw();
                for (let j = i + 1; j < particles.length; j++) {
                    const dx = particles[i].x - particles[j].x;
                    const dy = particles[i].y - particles[j].y;
                    const dist = Math.sqrt(dx * dx + dy * dy);
                    if (dist < 130) {
                        ctx.beginPath();
                        ctx.moveTo(particles[i].x, particles[i].y);
                        ctx.lineTo(particles[j].x, particles[j].y);
                        ctx.strokeStyle = `rgba(79, 70, 229, ${ (1 - dist / 130) * 0.06 })`;
                        ctx.lineWidth = 0.8;
                        ctx.stroke();
                    }
                }
            }
            requestAnimationFrame(animate);
        }
        animate();
        
        window.addEventListener('resize', () => {
            canvas.width = window.innerWidth;
            canvas.height = window.innerHeight;
        });
    </script>
    """,
    height=0
)

# Top Header Card
st.markdown("""
<div class="header-container">
    <div class="main-title">🔮 Telco Churn Advisor Pro</div>
    <div class="subtitle">Ensemble AI Risk Scoring, What-If Simulation & Retention Strategy Hub</div>
</div>
""", unsafe_allow_html=True)

# Helper function to render risk gauge
def render_gauge(probability):
    if probability < 0.35:
        risk_class = "risk-badge-low"
        risk_text = "Low Churn Risk"
        color = "#10B981"  # Mint Green
        color_glow = "rgba(16, 185, 129, 0.25)"
    elif probability < 0.65:
        risk_class = "risk-badge-medium"
        risk_text = "Medium Churn Risk"
        color = "#F59E0B"  # Amber/Orange
        color_glow = "rgba(245, 158, 11, 0.25)"
    else:
        risk_class = "risk-badge-high"
        risk_text = "High Churn Risk"
        color = "#EF4444"  # Red
        color_glow = "rgba(239, 68, 68, 0.25)"
        
    stroke_offset = 314.159 * (1 - probability)
    
    html = f"""
    <div class="gauge-container">
        <svg class="gauge-svg" viewBox="0 0 120 120" style="filter: drop-shadow(0 0 8px {color_glow});">
            <circle cx="60" cy="60" r="50" fill="none" stroke="rgba(0, 0, 0, 0.05)" stroke-width="8"></circle>
            <circle class="gauge-value" cx="60" cy="60" r="50" fill="none" stroke="{color}" 
                    stroke-dasharray="314.159" stroke-dashoffset="{stroke_offset}" stroke-width="8" 
                    stroke-linecap="round" transform="rotate(-90 60 60)"></circle>
        </svg>
        <div class="gauge-text">
            <span class="gauge-val-num" style="text-shadow: 0 0 10px {color_glow};">{probability:.1%}</span>
            <span class="gauge-label">{risk_text}</span>
        </div>
    </div>
    """
    return html, risk_class, risk_text

# Load model and encoders
@st.cache_resource
def load_assets():
    model = joblib.load('models/churn_model.pkl')
    encoders = joblib.load('models/encoders.pkl')
    return model, encoders

try:
    model, encoders = load_assets()
    assets_loaded = True
except Exception as e:
    st.error(f"⚠️ Failed to load models/encoders: {e}. Please ensure you run `python main.py` first to fit the pipeline and generate training assets.")
    assets_loaded = False

# Global feature order
feature_order = [
    'gender', 'SeniorCitizen', 'Partner', 'Dependents', 'tenure', 'PhoneService',
    'MultipleLines', 'InternetService', 'OnlineSecurity', 'OnlineBackup',
    'DeviceProtection', 'TechSupport', 'StreamingTV', 'StreamingMovies',
    'Contract', 'PaperlessBilling', 'PaymentMethod', 'MonthlyCharges', 'TotalCharges',
    'Tenure_MonthlyCharges', 'Avg_Charges', 'Senior_Tenure', 'Tenure_Group'
]

# Calculate Ensemble Feature Importances
def get_ensemble_feature_importances(model, feature_names):
    try:
        importances = np.zeros(len(feature_names))
        count = 0
        
        # 1. Random Forest
        if 'rf' in model.named_estimators_:
            rf = model.named_estimators_['rf']
            if hasattr(rf, 'feature_importances_'):
                rf_imp = rf.feature_importances_
                rf_imp = rf_imp / (np.sum(rf_imp) + 1e-10)
                importances += rf_imp
                count += 1
                
        # 2. Gradient Boosting
        if 'gb' in model.named_estimators_:
            gb = model.named_estimators_['gb']
            if hasattr(gb, 'feature_importances_'):
                gb_imp = gb.feature_importances_
                gb_imp = gb_imp / (np.sum(gb_imp) + 1e-10)
                importances += gb_imp
                count += 1
                
        # 3. Logistic Regression
        if 'lr' in model.named_estimators_:
            lr = model.named_estimators_['lr']
            if hasattr(lr, 'coef_'):
                lr_imp = np.abs(lr.coef_[0])
                lr_imp = lr_imp / (np.sum(lr_imp) + 1e-10)
                importances += lr_imp
                count += 1
                
        if count > 0:
            importances = importances / count
            importances = (importances / (np.sum(importances) + 1e-10)) * 100
            
            imp_df = pd.DataFrame({
                'Feature': feature_names,
                'Importance': importances
            }).sort_values(by='Importance', ascending=False)
            return imp_df
    except Exception as e:
        pass
        
    # Fallback weights in case parsing fails
    fallback = pd.DataFrame({
        'Feature': feature_names,
        'Importance': [100.0 / len(feature_names)] * len(feature_names)
    })
    return fallback

if assets_loaded:
    # Set up global state for baseline
    if 'baseline' not in st.session_state:
        st.session_state.baseline = None
        
    # Top tab layout
    tab_predict, tab_simulator, tab_insights, tab_bulk = st.tabs([
        "🔮 Predictor Hub",
        "⚖️ What-If Simulator",
        "📊 Feature Insights",
        "📂 Bulk Cohort Analyzer"
    ])
    
    # ------------------ INPUT PANEL (SHARED STATE) ------------------
    # Render input controls globally so they can drive all tabs
    with tab_predict:
        col_input, col_pred = st.columns([1.3, 1.0], gap="large")
        
        with col_input:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("<div class='section-title'>👤 Customer Profile & Demographics</div>", unsafe_allow_html=True)
            c1, c2, c3 = st.columns(3)
            with c1:
                gender = st.selectbox("Gender", ["Female", "Male"], key="gender")
                partner = st.selectbox("Has Partner?", ["No", "Yes"], key="partner")
            with c2:
                senior_citizen = st.selectbox("Senior Citizen?", ["No", "Yes"], key="senior")
                dependents = st.selectbox("Has Dependents?", ["No", "Yes"], key="dependents")
            with c3:
                paperless_billing = st.selectbox("Paperless Billing?", ["No", "Yes"], key="paperless")
            st.markdown("</div>", unsafe_allow_html=True)
            
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("<div class='section-title'>📄 Subscription & Billing Details</div>", unsafe_allow_html=True)
            c4, c5 = st.columns(2)
            with c4:
                contract = st.selectbox("Contract Type", ["Month-to-month", "One year", "Two year"], key="contract")
                payment_method = st.selectbox("Payment Method", [
                    "Bank transfer (automatic)", 
                    "Credit card (automatic)", 
                    "Electronic check", 
                    "Mailed check"
                ], key="payment")
            with c5:
                tenure = st.slider("Tenure (Months)", min_value=0, max_value=72, value=12, help="Months customer has stayed with company", key="tenure")
                monthly_charges = st.slider("Monthly Charges ($)", min_value=18.0, max_value=120.0, value=50.0, step=0.5, key="monthly")
                total_charges = st.number_input("Total Charges ($)", min_value=0.0, max_value=9000.0, value=600.0, step=10.0, key="total")
            st.markdown("</div>", unsafe_allow_html=True)
            
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("<div class='section-title'>🛠️ Services Subscribed</div>", unsafe_allow_html=True)
            c6, c7, c8 = st.columns(3)
            with c6:
                phone_service = st.selectbox("Phone Service", ["No", "Yes"], key="phone")
                multiple_lines = st.selectbox("Multiple Lines", ["No", "No phone service", "Yes"], key="lines")
                internet_service = st.selectbox("Internet Service", ["DSL", "Fiber optic", "No"], key="internet")
            with c7:
                online_security = st.selectbox("Online Security", ["No", "No internet service", "Yes"], key="security")
                online_backup = st.selectbox("Online Backup", ["No", "No internet service", "Yes"], key="backup")
                device_protection = st.selectbox("Device Protection", ["No", "No internet service", "Yes"], key="protection")
            with c8:
                tech_support = st.selectbox("Tech Support", ["No", "No internet service", "Yes"], key="support")
                streaming_tv = st.selectbox("Streaming TV", ["No", "No internet service", "Yes"], key="tv")
                streaming_movies = st.selectbox("Streaming Movies", ["No", "No internet service", "Yes"], key="movies")
            st.markdown("</div>", unsafe_allow_html=True)
            
        # Compile prediction input dataframe
        input_data = pd.DataFrame([{
            'gender': gender,
            'SeniorCitizen': 1 if senior_citizen == "Yes" else 0,
            'Partner': partner,
            'Dependents': dependents,
            'tenure': tenure,
            'PhoneService': phone_service,
            'MultipleLines': multiple_lines,
            'InternetService': internet_service,
            'OnlineSecurity': online_security,
            'OnlineBackup': online_backup,
            'DeviceProtection': device_protection,
            'TechSupport': tech_support,
            'StreamingTV': streaming_tv,
            'StreamingMovies': streaming_movies,
            'Contract': contract,
            'PaperlessBilling': paperless_billing,
            'PaymentMethod': payment_method,
            'MonthlyCharges': monthly_charges,
            'TotalCharges': total_charges
        }])
        
        # Encode categorical columns
        for col, le in encoders.items():
            if col in input_data.columns:
                input_data[col] = le.transform(input_data[col])
                
        # Generate engineered features
        input_data = create_features(input_data)
        input_data = input_data[feature_order]
        
        # Predict
        prediction = model.predict(input_data)[0]
        probability = model.predict_proba(input_data)[0][1]

        # ------------------ PREDICTION DISPLAY (TAB 1) ------------------
        with col_pred:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("<div class='section-title'>⚡ Churn Risk Assessment</div>", unsafe_allow_html=True)
            
            # Render SVG Gauge
            gauge_html, risk_class, risk_text = render_gauge(probability)
            st.markdown(gauge_html, unsafe_allow_html=True)
            
            # Sub-display details
            st.markdown(f"<div style='text-align: center; margin-bottom: 1.5rem;'><span class='risk-badge {risk_class}'>{risk_text}</span></div>", unsafe_allow_html=True)
            
            col_btns = st.columns([1, 1])
            with col_btns[0]:
                if st.button("💾 Save as Baseline", use_container_width=True, key="save_baseline_predict"):
                    st.toast("Profile saved as baseline!", icon="💾")
                    st.session_state.baseline = {
                        'probability': probability,
                        'prediction': prediction,
                        'display_features': {
                            'Contract': contract,
                            'Payment Method': payment_method,
                            'Tenure': tenure,
                            'Monthly Charges': monthly_charges,
                            'Total Charges': total_charges,
                            'Internet Service': internet_service,
                            'Tech Support': tech_support,
                            'Online Security': online_security,
                            'Paperless Billing': paperless_billing
                        }
                    }
            with col_btns[1]:
                if st.button("🔄 Reset Baseline", use_container_width=True, key="reset_baseline_predict"):
                    st.session_state.baseline = None
                    st.toast("Baseline reset successfully.")
                    
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Strategic Actions Card
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("<div class='section-title'>💡 Strategic Recommendations</div>", unsafe_allow_html=True)
            
            recs = []
            if contract == "Month-to-month":
                recs.append("🎯 **Upgrade Contract**: Customer is on a Month-to-month contract. Offering a 1-year or 2-year contract with a 10% discount typically reduces churn rate by up to 60%.")
            if payment_method == "Electronic check":
                recs.append("💳 **Automate Payments**: Electronic check payments correlate with higher churn. Incentivize moving to Credit Card or Bank Transfer autopay with a one-time $5 statement credit.")
            if internet_service == "Fiber optic" and tech_support == "No":
                recs.append("📞 **Tech Support Bundle**: Customer has high-speed Fiber Optic but no Tech Support. Propose adding standard Tech Support packages to minimize technical friction churn.")
            if tenure < 6:
                recs.append("🤝 **Onboarding Follow-up**: Customer is in their critical onboarding window (tenure &lt; 6 months). Schedule a relationship check-in call to ensure satisfaction.")
            if not recs:
                recs.append("✅ **Loyalty Rewards**: Customer profile is highly stable. Enroll in the standard customer loyalty rewards program to reinforce positive affinity.")
                
            for rec in recs:
                st.markdown(f"<div class='recommendation-card'>{rec}</div>", unsafe_allow_html=True)
                
            st.markdown("</div>", unsafe_allow_html=True)
            
            # Dynamic Playbook Panel
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.markdown("<div class='section-title'>📋 Retention Playbook Campaign</div>", unsafe_allow_html=True)
            
            playbook_actions = []
            if contract == "Month-to-month":
                playbook_actions.append("1. **Transition Offer**: Send automated email sequence offering 12 Months of service for the price of 10.")
            if payment_method == "Electronic check":
                playbook_actions.append("2. **Autopay Campaign**: Offer a one-time $10 account credit to set up autopay.")
            if internet_service == "Fiber optic" and tech_support == "No":
                playbook_actions.append("3. **VIP Tech Support**: Bundle 3 months of complimentary VIP Tech Support.")
            if tenure < 6:
                playbook_actions.append("4. **First-Year Check-in**: Set a task for relationship manager to call customer and verify service speed.")
                
            if not playbook_actions:
                playbook_actions.append("1. **Loyalty Rewards**: Enroll in the premier club and award 500 appreciation points.")
                
            playbook_text = "\n".join(playbook_actions)
            st.markdown(f"""
            **Audience Segment**: {gender}, {'Senior Citizen' if senior_citizen=='Yes' else 'Non-Senior'}  
            **Predicted Risk**: **{probability:.1%}** ({risk_text})
            
            **Campaign Actions:**
            {playbook_text}
            
            *Calculated dynamically based on active risk contributors.*
            """)
            st.markdown("</div>", unsafe_allow_html=True)

    # ------------------ WHAT-IF SIMULATOR (TAB 2) ------------------
    with tab_simulator:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("<div class='section-title'>⚖️ Live Churn Risk Comparison Simulator</div>", unsafe_allow_html=True)
        st.write("Compare different scenarios side-by-side. Make modifications in the **🔮 Predictor Hub** tab, save customer baselines, and see exactly how the risk meter shifts.")
        
        # Save baseline button for convenience
        col_sbtn = st.columns([1.5, 4])
        with col_sbtn[0]:
            if st.button("💾 Capture Current Profile as Baseline", use_container_width=True, key="save_baseline_sim"):
                st.session_state.baseline = {
                    'probability': probability,
                    'prediction': prediction,
                    'display_features': {
                        'Contract': contract,
                        'Payment Method': payment_method,
                        'Tenure': tenure,
                        'Monthly Charges': monthly_charges,
                        'Total Charges': total_charges,
                        'Internet Service': internet_service,
                        'Tech Support': tech_support,
                        'Online Security': online_security,
                        'Paperless Billing': paperless_billing
                    }
                }
                st.toast("Baseline captured!", icon="💾")
                
        if st.session_state.baseline is not None:
            base = st.session_state.baseline
            delta = probability - base['probability']
            
            col_b, col_d, col_s = st.columns([1.0, 0.7, 1.0], gap="large")
            
            with col_b:
                st.markdown("<h4 style='text-align: center; color: #475569;'>Baseline Case</h4>", unsafe_allow_html=True)
                b_gauge, _, _ = render_gauge(base['probability'])
                st.markdown(b_gauge, unsafe_allow_html=True)
                
                st.markdown("<div style='background: rgba(0,0,0,0.02); padding: 1.2rem; border-radius: 12px; border: 1px solid rgba(0,0,0,0.04); color: #334155;'>", unsafe_allow_html=True)
                for k, v in base['display_features'].items():
                    st.markdown(f"**{k}**: {v}")
                st.markdown("</div>", unsafe_allow_html=True)
                
            with col_d:
                st.markdown("<div style='height: 60px;'></div>", unsafe_allow_html=True)
                if delta < -0.005:
                    st.markdown(f"""
                    <div style='text-align: center;'>
                        <div class='delta-badge delta-decrease'>↓ {abs(delta):.1%} Risk Reduction</div>
                        <p style='color: #059669; font-size: 0.9rem; font-weight: 500;'>Success! The simulation indicates a reduced churn risk.</p>
                    </div>
                    """, unsafe_allow_html=True)
                elif delta > 0.005:
                    st.markdown(f"""
                    <div style='text-align: center;'>
                        <div class='delta-badge delta-increase'>↑ {delta:.1%} Risk Increase</div>
                        <p style='color: #DC2626; font-size: 0.9rem; font-weight: 500;'>Warning: The simulation points to an increased churn risk.</p>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown("""
                    <div style='text-align: center;'>
                        <div class='delta-badge delta-none'>No Delta</div>
                        <p style='color: #475569; font-size: 0.9rem;'>No significant difference found.</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
            with col_s:
                st.markdown("<h4 style='text-align: center; color: #0F172A;'>Simulated Case</h4>", unsafe_allow_html=True)
                s_gauge, _, _ = render_gauge(probability)
                st.markdown(s_gauge, unsafe_allow_html=True)
                
                st.markdown("<div style='background: rgba(79, 70, 229, 0.02); padding: 1.2rem; border-radius: 12px; border: 1px solid rgba(79, 70, 229, 0.08); color: #334155;'>", unsafe_allow_html=True)
                curr_features = {
                    'Contract': contract,
                    'Payment Method': payment_method,
                    'Tenure': tenure,
                    'Monthly Charges': monthly_charges,
                    'Total Charges': total_charges,
                    'Internet Service': internet_service,
                    'Tech Support': tech_support,
                    'Online Security': online_security,
                    'Paperless Billing': paperless_billing
                }
                for k, v in curr_features.items():
                    base_v = base['display_features'][k]
                    if v != base_v:
                        st.markdown(f"**{k}**: <span style='color: #EC4899; font-weight: 600;'>{v}</span> <span style='text-decoration: line-through; font-size: 0.8rem; color: #9CA3AF;'>(was {base_v})</span>", unsafe_allow_html=True)
                    else:
                        st.markdown(f"**{k}**: {v}")
                st.markdown("</div>", unsafe_allow_html=True)
        else:
            st.info("💡 Please set a baseline in the Predictor Hub or click the 'Capture Current Profile as Baseline' button to compare customer scenarios.")
            
        st.markdown("</div>", unsafe_allow_html=True)

    # ------------------ FEATURE INSIGHTS (TAB 3) ------------------
    with tab_insights:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("<div class='section-title'>📊 Global Feature Drivers (Model Ensemble)</div>", unsafe_allow_html=True)
        st.write("Calculated relative feature importances averaged across Random Forest, Gradient Boosting, & Logistic Regression models:")
        
        # Calculate ensemble features
        imp_df = get_ensemble_feature_importances(model, feature_order)
        top_features = imp_df.head(10)
        max_val = top_features['Importance'].max()
        
        chart_html = "<div class='importance-chart-container'>"
        for idx, row in top_features.iterrows():
            f_name = row['Feature']
            val = row['Importance']
            
            # Make readable
            readable = f_name.replace('_', ' ').title()
            if readable == 'Tenure Group': readable = 'Tenure Category'
            if readable == 'Tenure MonthlyCharges': readable = 'Tenure × Charges'
            if readable == 'Avg Charges': readable = 'Average Charges'
            if readable == 'Senior Tenure': readable = 'Senior Citizen Tenure'
            
            bar_width = (val / max_val) * 100
            
            chart_html += f"""
            <div class="importance-bar-wrapper">
                <div class="importance-label-row">
                    <span class="importance-feat-name">{readable}</span>
                    <span class="importance-val-num">{val:.1f}%</span>
                </div>
                <div class="importance-bar-bg">
                    <div class="importance-bar-fill" style="width: {bar_width}%;"></div>
                </div>
            </div>
            """
        chart_html += "</div>"
        st.markdown(chart_html, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
        
        # Static drivers cards
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("<div class='section-title'>🔍 Key Driver Explanations</div>", unsafe_allow_html=True)
        
        col_fd1, col_fd2 = st.columns(2)
        with col_fd1:
            st.markdown("""
            <div class="recommendation-card" style="border-left-color: #EF4444;">
                <h4 style="margin-top: 0; color: #0F172A;">📄 Contract Flexibility</h4>
                <p><strong>Month-to-month contracts</strong> represent the single highest predictor of churn. Moving customers to 1 or 2-year contracts drastically decreases attrition rates by establishing long-term billing agreements.</p>
            </div>
            <div class="recommendation-card" style="border-left-color: #3B82F6;">
                <h4 style="margin-top: 0; color: #0F172A;">🛠️ Sticky Services</h4>
                <p>Customers with <strong>Tech Support</strong>, <strong>Online Security</strong>, and <strong>Online Backup</strong> show extremely low churn rates. These services create high switching friction and should be bundled aggressively.</p>
            </div>
            """, unsafe_allow_html=True)
        with col_fd2:
            st.markdown("""
            <div class="recommendation-card" style="border-left-color: #F59E0B;">
                <h4 style="margin-top: 0; color: #0F172A;">💳 Billing Friction</h4>
                <p><strong>Electronic Check</strong> payment methods are correlated with high churn. Upgrading customers to automated billing (Credit Card or Bank Transfer) reduces voluntary and involuntary payment failures.</p>
            </div>
            <div class="recommendation-card" style="border-left-color: #10B981;">
                <h4 style="margin-top: 0; color: #0F172A;">⏳ The Onboarding Threshold</h4>
                <p>The first <strong>6 months of tenure</strong> are critical. Once a customer passes the 12-month mark, churn probability drops by over 70%, highlighting the need for proactive onboarding assistance.</p>
            </div>
            """, unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # ------------------ BULK COHORT ANALYZER (TAB 4) ------------------
    with tab_bulk:
        st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
        st.markdown("<div class='section-title'>📂 Bulk Cohort Analyzer</div>", unsafe_allow_html=True)
        st.write("Perform churn risk scoring on entire customer databases in seconds. Upload a CSV file or load a sample cohort from local databases.")
        
        if 'bulk_df' not in st.session_state:
            st.session_state.bulk_df = None
            
        col_bulk_btns = st.columns([1.5, 4])
        with col_bulk_btns[0]:
            if st.button("⚡ Load Sample Cohort (100 Accounts)", use_container_width=True):
                try:
                    raw_df = pd.read_csv('data/raw/WA_Fn-UseC_-Telco-Customer-Churn.csv')
                    st.session_state.bulk_df = raw_df.head(100).copy()
                    st.toast("Sample cohort loaded successfully!", icon="⚡")
                except Exception as e:
                    st.error(f"Could not load sample database: {e}")
                    
        uploaded_file = st.file_uploader("Upload Customer Cohort CSV File", type=["csv"], key="bulk_csv_uploader")
        if uploaded_file is not None:
            try:
                st.session_state.bulk_df = pd.read_csv(uploaded_file)
                st.toast("Cohort CSV uploaded successfully!", icon="📂")
            except Exception as e:
                st.error(f"Error parsing CSV file: {e}")
                
        if st.session_state.bulk_df is not None:
            bulk_df = st.session_state.bulk_df.copy()
            
            with st.spinner("Analyzing customer cohort..."):
                try:
                    # Save ID column
                    id_col = 'customerID' if 'customerID' in bulk_df.columns else None
                    if id_col:
                        ids = bulk_df[id_col].tolist()
                        bulk_proc = bulk_df.drop(id_col, axis=1)
                    else:
                        ids = [f"CUST-{i:04d}" for i in range(len(bulk_df))]
                        bulk_proc = bulk_df.copy()
                        
                    # Drop targets if present
                    if 'Churn' in bulk_proc.columns:
                        bulk_proc = bulk_proc.drop('Churn', axis=1)
                        
                    # TotalCharges numeric conversion
                    if 'TotalCharges' in bulk_proc.columns:
                        bulk_proc['TotalCharges'] = pd.to_numeric(bulk_proc['TotalCharges'], errors='coerce')
                        bulk_proc['TotalCharges'] = bulk_proc['TotalCharges'].fillna(0.0)
                        
                    # Safe categorical encoding
                    for col, le in encoders.items():
                        if col in bulk_proc.columns:
                            classes = set(le.classes_)
                            # Map unseen values to the first category class to prevent crashes
                            bulk_proc[col] = bulk_proc[col].astype(str).apply(lambda x: x if x in classes else str(le.classes_[0]))
                            bulk_proc[col] = le.transform(bulk_proc[col])
                            
                    # Feature engineering
                    bulk_proc = create_features(bulk_proc)
                    bulk_proc = bulk_proc[feature_order]
                    
                    # Predictions
                    probs = model.predict_proba(bulk_proc)[:, 1]
                    preds = model.predict(bulk_proc)
                    
                    # Summary metrics
                    export_df = bulk_df.copy()
                    export_df['Churn_Probability'] = probs
                    export_df['Churn_Prediction'] = preds
                    
                    total_c = len(export_df)
                    high_c = int((probs >= 0.65).sum())
                    avg_c = float(probs.mean())
                    high_rate = high_c / total_c
                    
                    # Display metrics
                    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)
                    col_m1, col_m2, col_m3, col_m4 = st.columns(4)
                    with col_m1:
                        st.markdown(f"""
                        <div class="glass-card" style="text-align: center; padding: 1.1rem; margin-bottom: 0.5rem;">
                            <div class="metric-label">Cohort Size</div>
                            <div class="metric-value">{total_c}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    with col_m2:
                        st.markdown(f"""
                        <div class="glass-card" style="text-align: center; padding: 1.1rem; margin-bottom: 0.5rem;">
                            <div class="metric-label">High Churn Risk</div>
                            <div class="metric-value">{high_c}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    with col_m3:
                        st.markdown(f"""
                        <div class="glass-card" style="text-align: center; padding: 1.1rem; margin-bottom: 0.5rem;">
                            <div class="metric-label">Avg. Churn Score</div>
                            <div class="metric-value">{avg_c:.1%}</div>
                        </div>
                        """, unsafe_allow_html=True)
                    with col_m4:
                        st.markdown(f"""
                        <div class="glass-card" style="text-align: center; padding: 1.1rem; margin-bottom: 0.5rem;">
                            <div class="metric-label">High-Risk Rate</div>
                            <div class="metric-value">{high_rate:.1%}</div>
                        </div>
                        """, unsafe_allow_html=True)
                        
                    # Top 10 High Risk Table
                    st.markdown("<h4 style='margin-top: 1rem;'>🚨 Top 10 Highest Risk Cohort Accounts</h4>", unsafe_allow_html=True)
                    export_df['customerID'] = ids
                    high_risk_cohort = export_df.sort_values(by='Churn_Probability', ascending=False).head(10)
                    
                    table_html = """
                    <table class="custom-table">
                        <thead>
                            <tr>
                                <th>Customer ID</th>
                                <th>Churn Score</th>
                                <th>Contract</th>
                                <th>Tenure</th>
                                <th>Monthly Charges</th>
                                <th>Recommended Action</th>
                            </tr>
                        </thead>
                        <tbody>
                    """
                    
                    for idx, row in high_risk_cohort.iterrows():
                        c_id = row['customerID']
                        prob = row['Churn_Probability']
                        contr = row.get('Contract', 'Unknown')
                        ten = row.get('tenure', 0)
                        monthly = row.get('MonthlyCharges', 0.0)
                        pay = row.get('PaymentMethod', '')
                        
                        if contr == 'Month-to-month':
                            rec = "Offer 1-year contract upgrade (+10% off)"
                        elif pay == 'Electronic check':
                            rec = "Incentivize CC/Autopay enrollment ($5 credit)"
                        elif ten < 6:
                            rec = "Schedule customer success onboarding call"
                        else:
                            rec = "Bundle Tech Support & backup services"
                            
                        risk_col = "#DC2626" if prob >= 0.65 else "#D97706"
                        
                        table_html += f"""
                            <tr>
                                <td><strong style="color: #4F46E5;">{c_id}</strong></td>
                                <td><span style="color: {risk_col}; font-weight: 700;">{prob:.1%}</span></td>
                                <td>{contr}</td>
                                <td>{ten} months</td>
                                <td>${monthly:.2f}</td>
                                <td><span style="color: #D97706; font-weight: 500;">💡 {rec}</span></td>
                            </tr>
                        """
                    table_html += "</tbody></table>"
                    st.markdown(table_html, unsafe_allow_html=True)
                    
                    # CSV Download Button
                    st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)
                    csv_export = export_df.to_csv(index=False).encode('utf-8')
                    st.download_button(
                        label="📥 Export Full Predictions Report (CSV)",
                        data=csv_export,
                        file_name="cohort_churn_predictions.csv",
                        mime="text/csv",
                        use_container_width=True
                    )
                except Exception as e:
                    st.error(f"Error processing cohort dataset: {e}")
                    import traceback
                    st.text(traceback.format_exc())
        st.markdown("</div>", unsafe_allow_html=True)
