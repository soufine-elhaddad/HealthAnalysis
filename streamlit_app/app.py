import os
import re
import streamlit as st
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI

# Load environment variables
load_dotenv()

# Streamlit App Configurations
st.set_page_config(
    page_title="Blood Work Analyzer",
    page_icon="🩸",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom Sleek CSS Styles
st.markdown("""
<style>
/* Modern visual typography */
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;600;700&display=swap');
html, body, [class*="css"] {
    font-family: 'Outfit', sans-serif;
}

/* Metric Cards Styling */
.metric-card {
    background: rgba(255, 255, 255, 0.05);
    border-radius: 12px;
    padding: 16px;
    border-left: 6px solid;
    margin-bottom: 16px;
    box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
    transition: transform 0.2s, box-shadow 0.2s;
}
.metric-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.15);
}
.metric-high {
    border-left-color: #ef4444;
    background: rgba(239, 68, 68, 0.05);
}
.metric-low {
    border-left-color: #3b82f6;
    background: rgba(59, 130, 246, 0.05);
}
.metric-normal {
    border-left-color: #10b981;
    background: rgba(16, 185, 129, 0.05);
}
.metric-title {
    font-size: 0.9rem;
    color: #9ca3af;
    text-transform: uppercase;
    letter-spacing: 0.05em;
    font-weight: 600;
}
.metric-value {
    font-size: 1.6rem;
    font-weight: 700;
    margin: 6px 0;
    color: #ffffff;
}
.metric-ref {
    font-size: 0.85rem;
    color: #9ca3af;
}
.badge {
    display: inline-block;
    padding: 3px 8px;
    font-size: 0.75rem;
    font-weight: 700;
    border-radius: 6px;
    float: right;
}
.badge-high { background-color: rgba(239, 68, 68, 0.2); color: #f87171; border: 1px solid #ef4444; }
.badge-low { background-color: rgba(59, 130, 246, 0.2); color: #60a5fa; border: 1px solid #3b82f6; }
.badge-normal { background-color: rgba(16, 185, 129, 0.2); color: #34d399; border: 1px solid #10b981; }

/* Custom containers for columns */
.food-box {
    background: rgba(255, 255, 255, 0.02);
    padding: 20px;
    border-radius: 12px;
    border: 1px solid rgba(255, 255, 255, 0.05);
    height: 100%;
}
.avoid-box {
    border-top: 4px solid #ef4444;
}
.eat-box {
    border-top: 4px solid #10b981;
}

/* Gradient text */
.gradient-text {
    background: linear-gradient(90deg, #ff7e5f, #feb47b);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    font-weight: 700;
}
</style>
""", unsafe_allow_html=True)

# Helper function to parse extracted values from Stage 1 LLM response
def parse_extracted_values(extracted_text):
    parsed = []
    lines = extracted_text.strip().split('\n')
    for line in lines:
        line = line.strip()
        if not line:
            continue
        # Remove markdown bullet points if present
        if line.startswith('- ') or line.startswith('* ') or line.startswith('• '):
            line = line[2:]
        line = line.replace('**', '') # remove bold tags
        
        parts = line.split('|')
        if len(parts) >= 3:
            name_val = parts[0].split(':')
            status_part = parts[1].split(':')
            ref_part = parts[2].split(':')
            
            name = name_val[0].strip()
            value = ':'.join(name_val[1:]).strip() if len(name_val) > 1 else ""
            status = status_part[1].strip().upper() if len(status_part) > 1 else "NORMAL"
            ref = ':'.join(ref_part[1:]).strip() if len(ref_part) > 1 else ""
            
            # Remove any trailing asterisks
            status = status.replace('*', '').strip()
            
            parsed.append({
                'name': name,
                'value': value,
                'status': status,
                'reference': ref
            })
    return parsed

# Function to render HTML metric cards
def render_metric_card(name, value, status, reference):
    status_class = "metric-normal"
    badge_class = "badge-normal"
    if "HIGH" in status:
        status_class = "metric-high"
        badge_class = "badge-high"
    elif "LOW" in status:
        status_class = "metric-low"
        badge_class = "badge-low"
        
    return f"""
    <div class="metric-card {status_class}">
        <span class="badge {badge_class}">{status}</span>
        <div class="metric-title">{name}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-ref">Reference: {reference}</div>
    </div>
    """

# Sidebar Configurations
with st.sidebar:
    st.image("https://img.icons8.com/color/96/blood-analysis.png", width=70)
    st.title("Settings")
    
    st.subheader("API Configuration")
    env_api_key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
    user_api_key = st.text_input("Enter Gemini API Key Override", type="password", help="If not provided, the app will attempt to use the key stored in your .env file.")
    
    # Determine which API key to use
    api_key_to_use = user_api_key if user_api_key.strip() else env_api_key
    
    st.subheader("Model Configuration")
    model_choice = st.selectbox(
        "Choose Gemini Model",
        ["gemini-2.5-flash", "gemini-2.5-pro", "gemini-1.5-flash", "gemini-1.5-pro"],
        index=0
    )
    
    temperature = st.slider("Temperature", min_value=0.0, max_value=1.0, value=0.2, step=0.1)
    
    st.subheader("Sample Reports")
    sample_choice = st.selectbox(
        "Load Sample Blood Work",
        ["None", "Lipids & Metabolic Panel (John Doe)"]
    )

# App Title & Header
st.markdown("<h1>🩸 <span class='gradient-text'>Universal Blood Work Analyzer</span></h1>", unsafe_allow_html=True)
st.write("A production-ready two-stage LLM analysis dashboard. Upload or paste medical laboratory reports to instantly flag clinical concerns and receive standard cardiovascular and glycemic health guidance.")

# Create the Tabs
tab_input, tab_dashboard, tab_recommendations = st.tabs([
    "📋 Blood Report Input",
    "📊 Extracted Biomarkers Dashboard",
    "🥗 Health Summary & Recommendations"
])

# Initialize session state variables
if "analyzed" not in st.session_state:
    st.session_state.analyzed = False
    st.session_state.extracted_text = ""
    st.session_state.analysis_text = ""
    st.session_state.parsed_metrics = []

# Populate with Sample Data if chosen
sample_report_text = ""
if sample_choice == "Lipids & Metabolic Panel (John Doe)":
    # Try reading the blood_work.txt file
    if os.path.exists("blood_work.txt"):
        with open("blood_work.txt", "r") as f:
            sample_report_text = f.read()
    else:
        # Fallback in case of path mismatches
        if os.path.exists("../blood_work.txt"):
            with open("../blood_work.txt", "r") as f:
                sample_report_text = f.read()

# Tab 1: Inputs and Execution
with tab_input:
    st.subheader("Load and Submit Report")
    
    # File Uploader
    uploaded_file = st.file_uploader("Upload Blood Report Text File (.txt)", type=["txt"])
    
    # Text Area
    default_text = ""
    if uploaded_file is not None:
        default_text = uploaded_file.read().decode("utf-8")
    elif sample_report_text:
        default_text = sample_report_text
        
    blood_report = st.text_area(
        "Paste or Edit Blood Report Details below:",
        value=default_text,
        height=350,
        placeholder="Patient: John Doe\nDate: May 7, 2026\n...\nTotal Cholesterol: 238 mg/dL (Normal: <200)..."
    )
    
    analyze_clicked = st.button("Start AI Analysis Pipeline", type="primary", use_container_width=True)

# Process Analysis when button clicked
if analyze_clicked:
    if not api_key_to_use:
        st.error("Missing API Key! Please enter your Google Gemini API key in the sidebar override or configure a `.env` file containing `GOOGLE_API_KEY`.")
    elif not blood_report.strip():
        st.warning("Please paste or load a valid blood report before submitting.")
    else:
        with st.spinner("Executing Stage 1: Parsing and classifying biomarkers..."):
            try:
                # Initialize Chat Model
                llm = ChatGoogleGenerativeAI(
                    model=model_choice, 
                    google_api_key=api_key_to_use,
                    temperature=temperature
                )
                
                # Stage 1: Extraction Prompt
                extraction_prompt = f"""
You are a medical data extraction assistant.

From the blood report below, extract ALL test values and classify each one as HIGH, LOW, or NORMAL 
based on the reference ranges provided in the report.

Format your response as a markdown bullet list:
- Test Name: value | Status: HIGH/LOW/NORMAL | Reference: range

Blood Report:
{blood_report}
"""
                extraction_response = llm.invoke(extraction_prompt)
                extracted_text = extraction_response.content
                
                # Store Stage 1 details in session state
                st.session_state.extracted_text = extracted_text
                st.session_state.parsed_metrics = parse_extracted_values(extracted_text)
                
            except Exception as e:
                st.error(f"Failed during Stage 1 Extraction: {e}")
                st.stop()
                
        with st.spinner("Executing Stage 2: Compiling universal diet plan and health summary..."):
            try:
                # Stage 2: Nutrition/Diet Prompt
                diet_prompt = f"""
You are a clinical nutritionist and health counselor.

Based on the blood work analysis below, write three clearly separated sections:

SECTION 1: HEALTH SUMMARY
Write a short health summary in 4-5 lines explaining the patient's condition in simple, non-technical language. Focus on the abnormal values.

SECTION 2: FOODS TO AVOID
Provide a practical bullet-point list of foods, ingredients, and lifestyle habits the patient should avoid or limit to improve their out-of-range biomarkers.

SECTION 3: FOODS TO EAT MORE OF
Provide a practical bullet-point list of foods and ingredients the patient should increase or prioritize to improve their out-of-range biomarkers.

Blood Work Analysis:
{extracted_text}
"""
                diet_response = llm.invoke(diet_prompt)
                st.session_state.analysis_text = diet_response.content
                st.session_state.analyzed = True
                
                st.success("Analysis complete! View the results in the tabs above.")
                
            except Exception as e:
                st.error(f"Failed during Stage 2 Generation: {e}")

# Tab 2: Dashboard Visualization
with tab_dashboard:
    if not st.session_state.analyzed:
        st.info("Please submit your report under the '📋 Blood Report Input' tab to generate the dashboard.")
    else:
        st.subheader("Biomarkers Status Overview")
        
        parsed = st.session_state.parsed_metrics
        high_metrics = [m for m in parsed if 'HIGH' in m['status']]
        low_metrics = [m for m in parsed if 'LOW' in m['status']]
        normal_metrics = [m for m in parsed if 'NORMAL' in m['status']]
        
        # Render Metrics inside nice layout columns
        col_high, col_low, col_normal = st.columns(3)
        
        with col_high:
            st.markdown("### 🔴 Out of Range (High)")
            if not high_metrics:
                st.write("No HIGH indicators found.")
            for m in high_metrics:
                st.markdown(render_metric_card(m['name'], m['value'], m['status'], m['reference']), unsafe_allow_html=True)
                
        with col_low:
            st.markdown("### 🔵 Out of Range (Low)")
            if not low_metrics:
                st.write("No LOW indicators found.")
            for m in low_metrics:
                st.markdown(render_metric_card(m['name'], m['value'], m['status'], m['reference']), unsafe_allow_html=True)
                
        with col_normal:
            st.markdown("### 🟢 Healthy Range (Normal)")
            if not normal_metrics:
                st.write("No NORMAL indicators found.")
            for m in normal_metrics:
                st.markdown(render_metric_card(m['name'], m['value'], m['status'], m['reference']), unsafe_allow_html=True)

# Tab 3: Detailed Reports & Actionable Advice
with tab_recommendations:
    if not st.session_state.analyzed:
        st.info("Please submit your report under the '📋 Blood Report Input' tab to generate health recommendations.")
    else:
        full_text = st.session_state.analysis_text
        
        # Parse the structured Stage 2 text
        health_summary = ""
        foods_to_avoid = ""
        foods_to_eat = ""
        
        parts = full_text.split("SECTION 2:")
        if len(parts) >= 2:
            health_summary = parts[0].replace("SECTION 1: HEALTH SUMMARY", "").strip()
            diet_parts = parts[1].split("SECTION 3:")
            foods_to_avoid = diet_parts[0].replace("FOODS TO AVOID", "").strip()
            foods_to_eat = diet_parts[1].replace("FOODS TO EAT MORE OF", "").strip() if len(diet_parts) >= 2 else ""
        else:
            health_summary = full_text
            
        # Display the parsed sections beautifully
        st.markdown("### 📋 Health Summary")
        st.info(health_summary if health_summary else "No summary generated.")
        
        st.markdown("---")
        st.markdown("### 🥗 Personalized Nutritional Guidance")
        
        col_avoid, col_eat = st.columns(2)
        
        with col_avoid:
            st.markdown('<div class="food-box avoid-box">', unsafe_allow_html=True)
            st.markdown("#### ❌ Foods & Habits to Avoid")
            if foods_to_avoid:
                st.markdown(foods_to_avoid)
            else:
                st.write("No specific restrictions provided.")
            st.markdown('</div>', unsafe_allow_html=True)
            
        with col_eat:
            st.markdown('<div class="food-box eat-box">', unsafe_allow_html=True)
            st.markdown("####  Foods to Include / Increase")
            if foods_to_eat:
                st.markdown(foods_to_eat)
            else:
                st.write("No specific inclusions provided.")
            st.markdown('</div>', unsafe_allow_html=True)
            
        st.markdown("---")
        
        # Add Download Report Capability
        compiled_markdown = f"""# AI Blood Work Analysis Report
Generated using {model_choice}

## 📊 Extracted Biomarkers
{st.session_state.extracted_text}

---

## 🥗 Health & Nutritional Guidance
{full_text}
"""
        st.download_button(
            label="Download Complete Markdown Report",
            data=compiled_markdown,
            file_name="blood_work_analysis_report.md",
            mime="text/markdown",
            use_container_width=True
        )
