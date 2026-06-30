import os
import io
import pandas as pd
import streamlit as st
import plotly.express as px
import google.generativeai as genai
from dotenv import load_dotenv
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

st.set_page_config(
    page_title="AI Business Insight Generator",
    page_icon="📊",
    layout="wide"
)

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    try:
        API_KEY = st.secrets["GEMINI_API_KEY"]
    except Exception:
        API_KEY = None

if API_KEY:
    genai.configure(api_key=API_KEY)

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #0f172a, #111827);
    color: white;
}
.main-title {
    font-size: 46px;
    font-weight: 900;
    color: #38bdf8;
}
.sub-title {
    font-size: 18px;
    color: #cbd5e1;
}
.card {
    background-color: #1e293b;
    padding: 22px;
    border-radius: 18px;
    box-shadow: 0 4px 18px rgba(0,0,0,0.35);
    margin-bottom: 18px;
}
</style>
""", unsafe_allow_html=True)


def create_pdf(content):
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4
    y = height - 50

    pdf.setFont("Helvetica-Bold", 18)
    pdf.drawString(40, y, "AI Business Insight Report")
    y -= 35

    pdf.setFont("Helvetica", 10)

    for line in content.split("\n"):
        if y < 50:
            pdf.showPage()
            y = height - 50
            pdf.setFont("Helvetica", 10)

        clean_line = line.replace("#", "").replace("*", "")
        pdf.drawString(40, y, clean_line[:100])
        y -= 15

    pdf.save()
    buffer.seek(0)
    return buffer


def generate_ai_insights(data_summary, business_goal):
    model = genai.GenerativeModel("gemini-2.5-flash")

    prompt = f"""
You are a senior Business Intelligence Analyst.

Analyze the following business data summary and generate professional business insights.

Business Goal:
{business_goal}

Data Summary:
{data_summary}

Give output in this exact format:

## Executive Summary

## Key Business KPIs

## Sales Performance Insights

## Profitability Insights

## Regional Performance Insights

## Category Performance Insights

## Problems Identified

## Business Recommendations

## Action Plan

## Final Conclusion

Use simple and professional language.
"""

    response = model.generate_content(prompt)
    return response.text


st.sidebar.title("⚙️ Settings")

if API_KEY:
    st.sidebar.success("✅ Gemini API Loaded")
else:
    st.sidebar.error("❌ Gemini API Not Found")

business_goal = st.sidebar.selectbox(
    "Business Goal",
    [
        "Improve Sales Performance",
        "Increase Profitability",
        "Identify Weak Regions",
        "Analyze Product Categories",
        "Generate Business Recommendations",
        "Create Executive Summary"
    ]
)

st.markdown("<div class='main-title'>📊 AI Business Insight Generator</div>", unsafe_allow_html=True)
st.markdown(
    "<div class='sub-title'>Upload CSV data and generate KPIs, charts, AI insights, recommendations, and reports.</div>",
    unsafe_allow_html=True
)

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("<div class='card'><h3>📈 KPI Dashboard</h3><p>Automatic sales, profit, and quantity KPIs.</p></div>", unsafe_allow_html=True)

with col2:
    st.markdown("<div class='card'><h3>🤖 AI Insights</h3><p>Gemini AI generates business recommendations.</p></div>", unsafe_allow_html=True)

with col3:
    st.markdown("<div class='card'><h3>📄 Reports</h3><p>Download business reports in TXT and PDF.</p></div>", unsafe_allow_html=True)

uploaded_file = st.file_uploader("📤 Upload Business CSV File", type=["csv"])

if uploaded_file:
    df = pd.read_csv(uploaded_file)

    st.success("✅ CSV file uploaded successfully!")

    with st.expander("📌 Preview Uploaded Dataset"):
        st.dataframe(df, use_container_width=True)

    numeric_columns = df.select_dtypes(include=["int64", "float64"]).columns.tolist()
    text_columns = df.select_dtypes(include=["object"]).columns.tolist()

    sales_col = st.selectbox("Select Sales Column", numeric_columns)
    profit_col = st.selectbox("Select Profit Column", numeric_columns)
    category_col = st.selectbox("Select Category Column", text_columns)
    region_col = st.selectbox("Select Region Column", text_columns)

    total_sales = df[sales_col].sum()
    total_profit = df[profit_col].sum()
    avg_sales = df[sales_col].mean()
    total_records = len(df)

    k1, k2, k3, k4 = st.columns(4)

    k1.metric("Total Sales", f"₹{total_sales:,.0f}")
    k2.metric("Total Profit", f"₹{total_profit:,.0f}")
    k3.metric("Average Sales", f"₹{avg_sales:,.0f}")
    k4.metric("Total Records", total_records)

    st.markdown("## 📊 Interactive Business Charts")

    category_sales = df.groupby(category_col)[sales_col].sum().reset_index()
    region_profit = df.groupby(region_col)[profit_col].sum().reset_index()

    fig1 = px.bar(
        category_sales,
        x=category_col,
        y=sales_col,
        title="Sales by Category",
        text_auto=True
    )

    fig2 = px.pie(
        region_profit,
        names=region_col,
        values=profit_col,
        title="Profit Share by Region"
    )

    st.plotly_chart(fig1, use_container_width=True)
    st.plotly_chart(fig2, use_container_width=True)

    data_summary = f"""
Rows: {len(df)}
Columns: {list(df.columns)}
Total Sales: {total_sales}
Total Profit: {total_profit}
Average Sales: {avg_sales}

Sales by Category:
{category_sales.to_string(index=False)}

Profit by Region:
{region_profit.to_string(index=False)}
"""

    if st.button("🚀 Generate AI Business Insights", use_container_width=True):
        if not API_KEY:
            st.error("Gemini API key not found. Add it in Streamlit Secrets.")
        else:
            try:
                with st.spinner("Generating AI business insights..."):
                    result = generate_ai_insights(data_summary, business_goal)

                st.success("✅ AI business insights generated!")

                st.markdown("## 🤖 AI Business Insight Report")
                st.markdown(result)

                pdf_file = create_pdf(result)

                st.download_button(
                    label="📥 Download TXT Report",
                    data=result,
                    file_name="AI_Business_Insight_Report.txt",
                    mime="text/plain",
                    use_container_width=True
                )

                st.download_button(
                    label="📄 Download PDF Report",
                    data=pdf_file,
                    file_name="AI_Business_Insight_Report.pdf",
                    mime="application/pdf",
                    use_container_width=True
                )

            except Exception as e:
                st.error("Something went wrong.")
                st.exception(e)

else:
    st.info("Upload a CSV file to start analysis.")