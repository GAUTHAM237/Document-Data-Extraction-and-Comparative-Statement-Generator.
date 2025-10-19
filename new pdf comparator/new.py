''''import fitz  # PyMuPDF
import re
import pandas as pd
import os
import time

def extract_sections_and_parameters(pdf_path):
    doc = fitz.open(pdf_path)
    data = []
    section = "Uncategorized"
    temp_key = None
    temp_val = ""

    section_keywords = {"Camera", "Menu", "Interface", "General", "Video", "Function", "Power", "Audio"}

    for page in doc:
        lines = page.get_text().split('\n')
        for line in lines:
            line = line.strip()
            if not line:
                continue

            # If the line is a standalone word and matches known section headers
            if line in section_keywords:
                if temp_key:
                    data.append((section, temp_key, temp_val.strip()))
                    temp_key, temp_val = None, ""
                section = line
                continue

            # Match "Key: Value" pattern
            if ":" in line:
                if temp_key:
                    data.append((section, temp_key, temp_val.strip()))
                    temp_key, temp_val = None, ""
                key, value = map(str.strip, line.split(":", 1))
                data.append((section, key, value))

            # Match "Key    Value" pattern with 2+ spaces
            elif re.match(r"(.+?)\s{2,}(.+)", line):
                if temp_key:
                    data.append((section, temp_key, temp_val.strip()))
                    temp_key, temp_val = None, ""
                key, value = re.match(r"(.+?)\s{2,}(.+)", line).groups()
                data.append((section, key.strip(), value.strip()))

            # Handle multiline value continuation
            elif temp_key:
                temp_val += " " + line

    if temp_key:
        data.append((section, temp_key, temp_val.strip()))

    return data

# ---------- MAIN EXECUTION ----------

pdf_path  = "C:\\Users\\gaut\\Downloads\\hikvision cctv color camera specs.pdf"


if not os.path.exists(pdf_path):
    raise FileNotFoundError(f"❌ PDF not found: {pdf_path}")

structured_data = extract_sections_and_parameters(pdf_path)

# Save to Excel
df = pd.DataFrame(structured_data, columns=["Section", "Parameter", "Value"])
timestamp = time.strftime("%Y%m%d_%H%M%S")
output_file = f"structured_hikvision_specs_{timestamp}.xlsx"
df.to_excel(output_file, index=False)

print(f"✅ Structured specs saved to: {output_file}")
'''