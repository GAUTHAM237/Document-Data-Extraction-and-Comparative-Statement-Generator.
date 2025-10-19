import streamlit as st
import os
import pdfplumber
import pandas as pd
import time
import rapidfuzz
from io import BytesIO

# Configuration
UPLOAD_FOLDER = 'Uploads'
PDF_DIRECTORY = r'C:\Users\egaut\OneDrive\Desktop\new pdf comparator'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Core functions
def data_extractor(pdf_path):
    try:
        print(f"Processing {pdf_path}...")
        param = {}
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    lines = text.split("\n")
                    for line in lines:
                        if ":" in line and "--" not in line:
                            parts = line.split(":", 1)
                            if len(parts) == 2 and parts[0].strip():
                                param[parts[0].strip()] = parts[1].strip()
                        elif "=" in line:
                            parts = line.split("=", 1)
                            if len(parts) == 2 and parts[0].strip():
                                param[parts[0].strip()] = parts[1].strip()
                tables = page.extract_tables()
                if tables:
                    for table in tables:
                        for row in table:
                            if len(row) >= 2 and row[0]:
                                param[row[0]] = "|".join(str(cell) for cell in row[1:] if cell)
            if not param:
                for page in pdf.pages:
                    text = page.extract_text()
                    if text:
                        param[f"page_{page.page_number}"] = text[:500]
        df = pd.DataFrame.from_dict(param, orient="index", columns=["Extracted Data"])
        print(f"Extracted {df.shape[0]} rows from {pdf_path}")
        # Save extracted data for debugging
        debug_path = os.path.join(UPLOAD_FOLDER, f"debug_{os.path.basename(pdf_path)}_{time.strftime('%Y%m%d_%H%M%S')}.csv")
        df.to_csv(debug_path, index=True)
        return df if not df.empty else pd.DataFrame()
    except Exception as e:
        print(f"Error extracting data from {pdf_path}: {e}")
        return pd.DataFrame()

def compare_multiple_files(data_dict):
    comparison_results = []
    pdf_names = list(data_dict.keys())
    for i, pdf1 in enumerate(pdf_names):
        for j, pdf2 in enumerate(pdf_names):
            if i >= j:
                continue
            df1, df2 = data_dict[pdf1], data_dict[pdf2]
            common_keys = set(df1.index).intersection(set(df2.index))
            # Fuzzy match keys if no exact matches
            fuzzy_pairs = []
            if not common_keys:
                for key1 in df1.index:
                    for key2 in df2.index:
                        if rapidfuzz.fuzz.ratio(key1, key2) > 70:  # Lowered threshold
                            fuzzy_pairs.append((key1, key2))
            for key1, key2 in fuzzy_pairs:
                similarity_score = rapidfuzz.fuzz.ratio(str(df1.loc[key1].values[0]), str(df2.loc[key2].values[0]))
                comparison_results.append([pdf1, pdf2, f"{key1} vs {key2}", similarity_score, df1.loc[key1].values[0], df2.loc[key2].values[0]])
            for key in common_keys:
                similarity_score = rapidfuzz.fuzz.ratio(str(df1.loc[key].values[0]), str(df2.loc[key].values[0]))
                comparison_results.append([pdf1, pdf2, key, similarity_score, df1.loc[key].values[0], df2.loc[key].values[0]])
    return pd.DataFrame(comparison_results, columns=["File1", "File2", "Key", "Similarity Score", "Data1", "Data2"])

# Streamlit UI
st.set_page_config(page_title="PDF Comparison Tool", layout="centered")
st.header("PDF Comparison Tool")
st.markdown("Upload a base PDF and one or more comparison PDFs to generate a comparison report.")

# File uploaders
base_pdf = st.file_uploader("Upload Base PDF", type=["pdf"], key="base_pdf")
compare_pdfs = st.file_uploader("Upload Comparison PDFs", type=["pdf"], accept_multiple_files=True, key="compare_pdfs")

# Initialize session state
if 'comparison_df' not in st.session_state:
    st.session_state.comparison_df = None
if 'output_file' not in st.session_state:
    st.session_state.output_file = None
if 'error' not in st.session_state:
    st.session_state.error = None

# Process button
if st.button("Generate Report"):
    if not base_pdf or not compare_pdfs:
        st.session_state.error = "Please upload a base PDF and at least one comparison PDF."
    else:
        try:
            # Save uploaded files
            pdf_files = []
            base_path = os.path.join(UPLOAD_FOLDER, base_pdf.name)
            with open(base_path, "wb") as f:
                f.write(base_pdf.getbuffer())
            pdf_files.append(base_path)

            for pdf in compare_pdfs:
                pdf_path = os.path.join(UPLOAD_FOLDER, pdf.name)
                with open(pdf_path, "wb") as f:
                    f.write(pdf.getbuffer())
                pdf_files.append(pdf_path)

            # Extract data
            extracted_data = {pdf: data_extractor(pdf) for pdf in pdf_files}
            for pdf, df in extracted_data.items():
                if df.empty:
                    st.session_state.error = f"No data extracted from {pdf}. Ensure PDF has text or tables."
                    raise Exception(st.session_state.error)

            # Compare files
            comparison_df = compare_multiple_files(extracted_data)
            if comparison_df.empty:
                st.session_state.error = "No common or similar keys found. Check debug CSVs in Uploads folder for extracted keys."
                raise Exception(st.session_state.error)

            # Save results
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            output_file = f"Comparison_{timestamp}.csv"
            output_path = os.path.join(UPLOAD_FOLDER, output_file)
            comparison_df.to_csv(output_path, index=False)

            # Save extracted data
            for pdf, df in extracted_data.items():
                if not df.empty:
                    pdf_filename = os.path.basename(pdf)
                    df.to_csv(os.path.join(UPLOAD_FOLDER, f"{pdf_filename}_extracted_{timestamp}.csv"), index=True)

            # Clean up uploaded PDFs
            for file in os.listdir(UPLOAD_FOLDER):
                if not file.startswith('Comparison_') and not file.endswith(f'_extracted_{timestamp}.csv') and not file.startswith('debug_'):
                    try:
                        os.remove(os.path.join(UPLOAD_FOLDER, file))
                    except Exception as e:
                        print(f"Error cleaning up {file}: {e}")

            # Store results
            st.session_state.comparison_df = comparison_df
            st.session_state.output_file = output_path
            st.session_state.error = None

        except Exception as e:
            if not st.session_state.error:
                st.session_state.error = f"Error processing files: {str(e)}"

# Display results
if st.session_state.error:
    st.error(st.session_state.error)

if st.session_state.comparison_df is not None:
    st.success("Comparison completed! Results displayed below.")
    st.subheader("Comparison Results")
    st.dataframe(st.session_state.comparison_df)

    # Provide CSV download
    with open(st.session_state.output_file, "rb") as f:
        csv_data = f.read()
    st.download_button(
        label="Download Comparison CSV",
        data=csv_data,
        file_name=os.path.basename(st.session_state.output_file),
        mime="text/csv"
    )
    