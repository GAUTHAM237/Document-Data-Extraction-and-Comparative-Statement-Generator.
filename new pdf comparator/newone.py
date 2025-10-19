''''import fitz  # PyMuPDF
import re
import pandas as pd
import os
import time

def extract_sectioned_parameters(pdf_path):
    doc = fitz.open(pdf_path)
    data = []
    current_section = "Uncategorized"
    temp_key = None
    temp_value = ""

    section_keywords = {"Camera", "Menu", "Interface", "General"}

    for page in doc:
        text = page.get_text()
        lines = text.split('\n')

        for line in lines:
            line = line.strip()

            # Skip empty lines
            if not line:
                continue

            # Check if line is a section header
            if line in section_keywords:
                if temp_key:
                    data.append((current_section, temp_key, temp_value.strip()))
                    temp_key, temp_value = None, ""
                current_section = line
                continue

            # Match key-value formats
            if ":" in line:
                if temp_key:
                    data.append((current_section, temp_key, temp_value.strip()))
                    temp_key, temp_value = None, ""

                parts = line.split(":", 1)
                key, value = parts[0].strip(), parts[1].strip()
                if key and value:
                    data.append((current_section, key, value))
                else:
                    temp_key = key
                    temp_value = value

            elif re.match(r"(.+?)\s{2,}(.+)", line):
                if temp_key:
                    data.append((current_section, temp_key, temp_value.strip()))
                    temp_key, temp_value = None, ""

                match = re.match(r"(.+?)\s{2,}(.+)", line)
                if match:
                    key, value = match.groups()
                    data.append((current_section, key.strip(), value.strip()))

            elif temp_key:
                temp_value += " " + line

    if temp_key:
        data.append((current_section, temp_key, temp_value.strip()))

    return data

# ------------ MAIN RUNNER ----------------

pdf_path = "C:\\Users\\egaut\\Downloads\\hikvision cctv color camera specs.pdf"

if not os.path.exists(pdf_path):
    raise FileNotFoundError(f"❌ File not found: {pdf_path}")

data = extract_sectioned_parameters(pdf_path)

# Save to Excel
df = pd.DataFrame(data, columns=["Section", "Parameter", "Value"])
timestamp = time.strftime("%Y%m%d_%H%M%S")
output_file = f"sectioned_parameters_{timestamp}.xlsx"
df.to_excel(output_file, index=False)

print(f"\n✅ Sectioned parameters extracted and saved to:\n{output_file}")
'''