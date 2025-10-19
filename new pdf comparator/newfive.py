import streamlit as st
import os
import pdfplumber
import pandas as pd
import time
import rapidfuzz
from io import BytesIO
import re

# Configuration
UPLOAD_FOLDER = 'Uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Set page configuration
st.set_page_config(
    page_title="Advanced PDF Document Comparison and Analysis System for Technical Documentation",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Professional CSS styling
def load_professional_css():
    st.markdown("""
    <style>
    :root {
        --primary-orange: #FF6F00;
        --primary-blue: #0D47A1;
        --secondary-blue: #1976D2;
        --white: #FFFFFF;
        --light-gray: #F5F5F5;
    }

    .main .block-container {
        padding-top: 1rem;
    }

    .main-header {
        background: linear-gradient(135deg, var(--primary-orange) 0%, var(--primary-blue) 100%);
        padding: 3rem 2rem;
        border-radius: 15px;
        margin-bottom: 2rem;
        color: var(--white);
        text-align: center;
        box-shadow: 0 8px 32px rgba(0,0,0,0.2);
        position: relative;
        overflow: hidden;
    }

    .header-text {
        color: white !important;
        font-size: 2.8rem !important;
        font-weight: 800 !important;
        text-shadow: 3px 3px 6px rgba(0,0,0,0.8);
        text-align: center;
        margin: 0;
        letter-spacing: 1px;
        position: relative;
        z-index: 1;
    }

    .subtext {
        color: #e8f4fd !important;
        font-size: 1.4rem !important;
        font-weight: 500 !important;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.7);
        text-align: center;
        margin-top: 1rem;
        position: relative;
        z-index: 1;
    }

    .project-title-container {
        text-align: center;
        margin: 2rem 0;
        padding: 2rem;
        background: linear-gradient(45deg, rgba(255,111,0,0.1), rgba(13,71,161,0.1));
        border-radius: 15px;
        border: 2px solid var(--primary-orange);
    }

    .project-title {
        color: var(--primary-blue);
        font-size: 2.2rem;
        font-weight: 700;
        margin: 0;
        text-align: center;
        line-height: 1.3;
    }

    .project-subtitle {
        color: var(--primary-orange);
        font-size: 1.2rem;
        font-weight: 500;
        margin: 1rem 0 0 0;
        text-align: center;
    }

    .feature-card {
        background: var(--white);
        padding: 2rem;
        border-radius: 15px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.1);
        margin: 1.5rem 0;
        border-left: 6px solid var(--primary-orange);
        border-top: 2px solid var(--secondary-blue);
        transition: transform 0.3s ease, box-shadow 0.3s ease;
    }

    .feature-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 8px 30px rgba(0,0,0,0.15);
    }

    .feature-card h3 {
        color: var(--primary-blue);
        font-weight: 700;
        margin-bottom: 1rem;
    }

    .feature-card p, .feature-card li {
        color: #333;
        font-size: 1.1rem;
        line-height: 1.6;
    }

    .info-box {
        background: linear-gradient(135deg, #E3F2FD 0%, #BBDEFB 100%);
        border: 2px solid var(--secondary-blue);
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1.5rem 0;
        color: var(--primary-blue);
        font-weight: 500;
    }

    .success-box {
        background: linear-gradient(135deg, #E8F5E8 0%, #C8E6C9 100%);
        border: 2px solid #43A047;
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1.5rem 0;
        color: #2E7D32;
        font-weight: 500;
    }

    .warning-box {
        background: linear-gradient(135deg, #FFF8E1 0%, #FFECB3 100%);
        border: 2px solid var(--primary-orange);
        border-radius: 12px;
        padding: 1.5rem;
        margin: 1.5rem 0;
        color: #E65100;
        font-weight: 500;
    }

    .stButton > button {
        background: linear-gradient(135deg, var(--primary-orange) 0%, #FF8F00 100%);
        color: var(--white);
        border: none;
        border-radius: 10px;
        padding: 0.8rem 2rem;
        font-weight: 700;
        font-size: 1.1rem;
        transition: all 0.3s ease;
        text-transform: uppercase;
        letter-spacing: 1px;
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, var(--primary-blue) 0%, #1565C0 100%);
        transform: translateY(-3px);
        box-shadow: 0 6px 20px rgba(0,0,0,0.3);
    }

    .css-1d391kg {
        background: linear-gradient(180deg, var(--primary-blue) 0%, var(--secondary-blue) 100%);
    }

    .css-1d391kg .css-17eq0hr {
        color: white;
        font-weight: 600;
    }

    .metric-card {
        background: linear-gradient(135deg, var(--white) 0%, var(--light-gray) 100%);
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 15px rgba(0,0,0,0.1);
        text-align: center;
        border-top: 4px solid var(--primary-orange);
        margin: 1rem 0;
    }

    .metric-card h2 {
        color: var(--primary-blue);
        font-size: 2.5rem;
        font-weight: 800;
        margin: 0;
    }

    .metric-card h4 {
        color: var(--primary-orange);
        font-weight: 600;
        margin: 0.5rem 0;
    }

    .metric-card p {
        color: #666;
        margin: 0;
    }

    .overview-section {
        background: linear-gradient(135deg, rgba(255,111,0,0.05) 0%, rgba(13,71,161,0.05) 100%);
        padding: 2rem;
        border-radius: 15px;
        border: 2px solid var(--primary-orange);
        margin: 2rem 0;
    }

    .overview-section h3 {
        color: var(--primary-blue);
        font-weight: 700;
        text-align: center;
        margin-bottom: 1rem;
    }
    </style>
    """, unsafe_allow_html=True)

def extract_specifications(pdf_path):
    """Extract specifications from PDF tables and key-value pairs"""
    specifications = {}
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                # Method 1: Extract tables
                tables = page.extract_tables()
                if tables:
                    for table in tables:
                        if table and len(table) > 0:
                            # Check if table has headers like "Parameter" and "Value"
                            for row in table:
                                if row and len(row) >= 2:
                                    # Skip header row
                                    if row[0] and row[1] and row[0].lower() not in ['parameter', 'specification', 'feature']:
                                        key = str(row[0]).strip()
                                        value = str(row[1]).strip()
                                        if key and value and key != 'None' and value != 'None':
                                            # Clean the key and value
                                            key = re.sub(r'[^\w\s]', '', key).strip()
                                            value = re.sub(r'[^\w\s$.]', '', value).strip()
                                            if key and value:
                                                specifications[key] = value
                
                # Method 2: Extract from text using patterns
                text = page.extract_text()
                if text:
                    lines = text.split('\n')
                    for line in lines:
                        line = line.strip()
                        # Look for key-value patterns
                        if '|' in line:
                            parts = line.split('|')
                            if len(parts) >= 2:
                                key = parts[0].strip()
                                value = parts[1].strip()
                                if key and value and key.lower() not in ['parameter', 'value', '']:
                                    key = re.sub(r'[^\w\s]', '', key).strip()
                                    value = re.sub(r'[^\w\s$.]', '', value).strip()
                                    if key and value:
                                        specifications[key] = value
                        
                        # Look for colon-separated patterns
                        elif ':' in line:
                            parts = line.split(':', 1)
                            if len(parts) == 2:
                                key = parts[0].strip()
                                value = parts[1].strip()
                                if key and value and len(key) < 50:
                                    key = re.sub(r'[^\w\s]', '', key).strip()
                                    value = re.sub(r'[^\w\s$.]', '', value).strip()
                                    if key and value:
                                        specifications[key] = value
    
    except Exception as e:
        st.error(f"Error extracting specifications: {str(e)}")
    
    return specifications

def compare_specifications(base_specs, compare_specs, compare_filename):
    """Compare specifications between base and comparison PDFs"""
    comparison_results = []
    
    # Get all unique keys
    all_keys = set(base_specs.keys()) | set(compare_specs.keys())
    
    for key in all_keys:
        base_value = base_specs.get(key, "Not Found")
        compare_value = compare_specs.get(key, "Not Found")
        
        # Calculate similarity
        if base_value != "Not Found" and compare_value != "Not Found":
            similarity = rapidfuzz.fuzz.ratio(str(base_value), str(compare_value))
            match_type = "Exact Match" if similarity == 100 else "Partial Match"
        elif base_value == "Not Found":
            similarity = 0
            match_type = "Missing in Base"
        elif compare_value == "Not Found":
            similarity = 0
            match_type = "Missing in Compare"
        else:
            similarity = 0
            match_type = "No Match"
        
        comparison_results.append({
            'Specification': key,
            'Base_Value': base_value,
            'Compare_Value': compare_value,
            'Similarity_Score': similarity,
            'Match_Type': match_type,
            'Compare_File': compare_filename
        })
    
    return pd.DataFrame(comparison_results)

# Professional Home Page
def professional_home_page():
    load_professional_css()
    
    # Project Title Section
    st.markdown("""
    <div class="project-title-container">
        <h1 class="project-title">Advanced PDF Document Comparison and Analysis System for Technical Documentation</h1>
        <p class="project-subtitle">Indian Space Research Organisation</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Main Header
    st.markdown("""
    <div class="main-header">
        <h1 class="header-text">🚀 Specification Comparison Platform</h1>
        <p class="subtext">Advanced PDF Specification Extraction and Comparison System</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Overview Section
    st.markdown("""
    <div class="overview-section">
        <h3>🎯 System Overview</h3>
        <p style="font-size: 1.1rem; line-height: 1.7; color: #333; text-align: center;">
            This system extracts specifications from PDF tables and compares them side-by-side. 
            Perfect for comparing technical specifications, product datasheets, and equipment parameters.
        </p>
    </div>
    """, unsafe_allow_html=True)

# Enhanced Analysis Page
def professional_analysis_page():
    load_professional_css()
    
    st.markdown("""
    <div class="main-header">
        <h1 class="header-text">📄 Specification Comparison Analysis</h1>
        <p class="subtext">Extract and Compare Technical Specifications</p>
    </div>
    """, unsafe_allow_html=True)

    # File uploaders
    base_pdf = st.file_uploader("🎯 Select Base Specification PDF", type=["pdf"], key="base_pdf")
    compare_pdfs = st.file_uploader("📊 Select Comparison Specification PDFs", type=["pdf"], 
                                  accept_multiple_files=True, key="compare_pdfs")

    if st.button("🚀 Compare Specifications", use_container_width=True):
        if base_pdf and compare_pdfs:
            with st.spinner("🔄 Extracting specifications..."):
                try:
                    # Save base PDF
                    base_path = os.path.join(UPLOAD_FOLDER, base_pdf.name)
                    with open(base_path, "wb") as f:
                        f.write(base_pdf.getbuffer())
                    
                    # Extract specifications from base PDF
                    st.write("### 🔍 Extracting Base Specifications...")
                    base_specs = extract_specifications(base_path)
                    
                    if not base_specs:
                        st.error("❌ No specifications found in base PDF")
                        return
                    
                    st.success(f"✅ Extracted {len(base_specs)} specifications from base document")
                    
                    # Show base specifications
                    st.write("**Base Specifications:**")
                    base_df = pd.DataFrame(list(base_specs.items()), columns=['Specification', 'Value'])
                    st.dataframe(base_df, use_container_width=True)
                    
                    # Process comparison files
                    all_comparison_results = []
                    
                    for pdf in compare_pdfs:
                        st.write(f"### 🔄 Processing {pdf.name}...")
                        compare_path = os.path.join(UPLOAD_FOLDER, pdf.name)
                        with open(compare_path, "wb") as f:
                            f.write(pdf.getbuffer())
                        
                        # Extract specifications from comparison PDF
                        compare_specs = extract_specifications(compare_path)
                        
                        if not compare_specs:
                            st.warning(f"⚠️ No specifications found in {pdf.name}")
                            continue
                        
                        st.success(f"✅ Extracted {len(compare_specs)} specifications from {pdf.name}")
                        
                        # Show comparison specifications
                        st.write(f"**{pdf.name} Specifications:**")
                        comp_df = pd.DataFrame(list(compare_specs.items()), columns=['Specification', 'Value'])
                        st.dataframe(comp_df, use_container_width=True)
                        
                        # Compare specifications
                        comparison_df = compare_specifications(base_specs, compare_specs, pdf.name)
                        all_comparison_results.append(comparison_df)
                    
                    if not all_comparison_results:
                        st.error("❌ No valid specification comparisons could be generated")
                        return
                    
                    # Combine and display results
                    final_df = pd.concat(all_comparison_results, ignore_index=True)
                    
                    if final_df.empty:
                        st.warning("⚠️ No specification comparisons found")
                    else:
                        st.markdown("""
                        <div class="success-box" style="text-align: center;">
                            <h3>🎉 Specification Comparison Complete!</h3>
                            <p>Successfully compared all specifications</p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Enhanced Summary metrics
                        col1, col2, col3, col4 = st.columns(4)
                        
                        with col1:
                            st.markdown(f"""
                            <div class="metric-card">
                                <h2>{len(final_df)}</h2>
                                <h4>Total Specs</h4>
                                <p>Specifications compared</p>
                            </div>
                            """, unsafe_allow_html=True)
                        
                        with col2:
                            avg_score = final_df['Similarity_Score'].mean()
                            st.markdown(f"""
                            <div class="metric-card">
                                <h2>{avg_score:.1f}%</h2>
                                <h4>Average Similarity</h4>
                                <p>Overall match rate</p>
                            </div>
                            """, unsafe_allow_html=True)
                        
                        with col3:
                            exact_matches = len(final_df[final_df['Similarity_Score'] == 100])
                            st.markdown(f"""
                            <div class="metric-card">
                                <h2>{exact_matches}</h2>
                                <h4>Exact Matches</h4>
                                <p>100% identical specs</p>
                            </div>
                            """, unsafe_allow_html=True)
                        
                        with col4:
                            differences = len(final_df[final_df['Similarity_Score'] < 100])
                            st.markdown(f"""
                            <div class="metric-card">
                                <h2>{differences}</h2>
                                <h4>Differences</h4>
                                <p>Non-matching specs</p>
                            </div>
                            """, unsafe_allow_html=True)
                        
                        # Display detailed comparison results
                        st.subheader("📊 Detailed Specification Comparison")
                        
                        # Filter options
                        match_types = final_df['Match_Type'].unique()
                        selected_types = st.multiselect("🔍 Filter by Match Type:", match_types, default=match_types)
                        
                        filtered_df = final_df[final_df['Match_Type'].isin(selected_types)]
                        
                        # Sort by similarity score (descending)
                        filtered_df = filtered_df.sort_values('Similarity_Score', ascending=False)
                        
                        # Display with color coding
                        st.dataframe(
                            filtered_df.style.format({'Similarity_Score': '{:.1f}%'}),
                            use_container_width=True
                        )
                        
                        # Save and download
                        timestamp = time.strftime("%Y%m%d_%H%M%S")
                        output_file = f"Specification_Comparison_{timestamp}.csv"
                        output_path = os.path.join(UPLOAD_FOLDER, output_file)
                        final_df.to_csv(output_path, index=False)
                        
                        with open(output_path, "rb") as f:
                            csv_data = f.read()
                        
                        st.download_button(
                            label="📥 Download Specification Comparison Report",
                            data=csv_data,
                            file_name=output_file,
                            mime="text/csv"
                        )
                    
                except Exception as e:
                    st.error(f"❌ Analysis Error: {str(e)}")
                    import traceback
                    st.code(traceback.format_exc())
        else:
            st.error("Please upload both base and comparison specification documents")

# Initialize session state
if 'page' not in st.session_state:
    st.session_state.page = 'Home'

# Professional Sidebar navigation
with st.sidebar:
    st.markdown("""
    <div style="text-align: center; padding: 1.5rem; background: linear-gradient(135deg, #FF6F00, #0D47A1); border-radius: 10px; margin-bottom: 1rem;">
        <h3 style="color: white; margin: 0; font-size: 1.2rem; line-height: 1.3;">Advanced PDF Document Comparison and Analysis System</h3>
        <p style="color: #e0e0e0; margin: 0.5rem 0 0 0; font-size: 0.9rem;">for Technical Documentation</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("### 🧭 Navigation")
    
    if st.button("🏠 Home", use_container_width=True):
        st.session_state.page = 'Home'
    
    if st.button("📄 Specification Analysis", use_container_width=True):
        st.session_state.page = 'Analysis'

# Page routing
if st.session_state.page == 'Home':
    professional_home_page()
elif st.session_state.page == 'Analysis':
    professional_analysis_page()
