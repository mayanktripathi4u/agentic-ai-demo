from dotenv import load_dotenv
import streamlit as st
from langchain_google_genai import ChatGoogleGenerativeAI

load_dotenv()

st.set_page_config(page_title="Blood Work Analuzer", layout="wide")

llm = ChatGoogleGenerativeAI(model="gemma-4-31b-it")

st.markdown("""
<style>
.scroll-box {
    height: 230px;
    overflow-y: auto;
    padding: 12px 16px;
    border: 1px solid #333;
    border-radius: 8px;
    background-color: #1e1e1e;
    font-size: 0.9rem;
    line-height: 1.6;
}
.scroll-box p, .scroll-box li {
    color: #e0e0e0;
}
.section-label {
    font-size: 1.1rem;
    font-weight: 600;
    margin-bottom: 6px;
    color: #ffffff;
}
</style>
""", unsafe_allow_html=True)

st.title("Blood Work Analyzer")

left_col, right_col = st.columns([1,1])

with left_col:
    st.subheader("Blood Work Report")
    blood_report = st.text_area(
        label = "Paste your report below",
        height=500,
        placeholder="Paste your blood work report here...",
        label_visibility="collapsed"
    )
    analyze_clicked = st.button("Analyze", type="primary", use_container_width=True)


with right_col:
    st.subheader("Health Summary")
    health_box = st.empty()
    health_box.markdown('<div class="scroll-box"></div>', unsafe_allow_html=True)

    st.subheader("Suggested Diet Plan")
    diet_box = st.empty()
    diet_box.markdown('<div class="scroll-box"></div>', unsafe_allow_html=True)

if analyze_clicked:
    if not blood_report.strip():
        with left_col:
            st.warning("Please paste a blood work report before analyzing...")
    else:
        with st.spinner("Analyzing your blood work..."):
            # Stage 1: Extract and Flag Abnormal values
            extract_prompt = f"""
                You are a medical data extraction assistant.
                From the blood report below, extract ALL test values, and classify each one as HIGH, LOW, or NORMAL based on the reference ranges provided in the report.
                
                Format your response as:
                - Test Name: value | Status: HIGH/LOW/NORMAL | Reference: range
                
                Blood Report:\n
                {blood_report}
            """
            extraction_resp = llm.invoke(extract_prompt)
            extracted_values = extraction_resp.text

            # Stage 2: Health Summary and Diet Plan
            diet_prompt = f"""
                You are a clinical nutritionist specializing in Indian dietry habits.
                
                Based on the blood work analysis below, write:
                1. A short health summary in 4-5 lines explaining the patient's condition in simple language.
                2. A sort, practical Indian diet plan having only two sections (1) Foods to avoid and (2) Foods to eat more of.
                    Do not include any other sections in diet plan.
                
                Blood Work Analysis: \n
                {extracted_values}
            """
            diet_resp = llm.invoke(diet_prompt)
            full_response = diet_resp.text

        # Split response into two sections
        if "SECTION 2" in full_response:
            parts = full_response.split("SECTION 2")
            health_summary = parts[0].replace("SECTION 1 - HEALTH SUMMARY:", "").replace("SECTION 1", "").strip()
            diet_plan = ("SECTION 2" + parts[1]).replace("SECTION 2 - INDIAN DIET PLAN:", "").replace("SECTION 2","").strip()
        else:
            health_summary = full_response
            diet_plan = ""

        # Render into fixed-height scrollable boxes
        health_box.markdown(
            f'<div class="scroll-box">{health_summary}</div>',
            unsafe_allow_html=True
        )
        diet_box.markdown(
            f'<div class="scroll-box">{diet_plan if diet_plan else full_response}</div>',
            unsafe_allow_html=True
        )


"""
To Run this app:
1. Create a virtual environment and install dependencies from requirements.txt
2. Create a .env file in the root directory with the following content:
GOOGLE_API_KEY=your_google_api_key_here
GROQ_API_KEY=your_groq_api_key_here
3. Run the app using the command: streamlit run app.py

"""