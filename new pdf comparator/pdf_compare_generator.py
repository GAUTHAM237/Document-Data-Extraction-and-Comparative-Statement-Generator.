''''import fitz  # PyMuPDF
import pandas as pd
import re
import time
import os

# ✅ Change these to your actual file names
base_pdf = "C:\\Users\\egaut\\Downloads\\hikvision cctv color camera specs.pdf"
compare_pdf = "C:\\Users\\egaut\\Downloads\\axis cctv spec sheet.pdf"

# ✅ Check that files exist
if not os.path.isfile(base_pdf):
    raise FileNotFoundError(f"Base PDF not found: {base_pdf}")
if not os.path.isfile(compare_pdf):
    raise FileNotFoundError(f"Compare PDF not found: {compare_pdf}")

# ✅ Extract parameters using layout-aware logic
def extract_parameters_with_position(pdf_path):
    parameters = {}
    doc = fitz.open(pdf_path)

    for page in doc:
        blocks = page.get_text("dict")["blocks"]
        for block in blocks:
            if "lines" in block:
                for line in block["lines"]:
                    text_line = " ".join([span["text"] for span in line["spans"]]).strip()

                    # Match "Key: Value"
                    match = re.match(r"(.+?):\s*(.+)", text_line)
                    if match:
                        key, value = match.groups()
                        parameters[key.strip()] = value.strip()
                    else:
                        # Match "Key    Value" (separated by multiple spaces)
                        match_alt = re.match(r"(.+?)\s{2,}(.+)", text_line)
                        if match_alt:
                            key, value = match_alt.groups()
                            parameters[key.strip()] = value.strip()

    return parameters

# ✅ Compare parameters
def compare_parameters(base_dict, compare_dict):
    result = {}
    all_keys = set(base_dict.keys()).union(compare_dict.keys())

    for key in sorted(all_keys):
        base_val = base_dict.get(key, "Not Found")
        compare_val = compare_dict.get(key, "Not Found")

        if base_val == compare_val:
            status = "Identical"
        elif base_val == "Not Found":
            status = "Only in Compare PDF"
        elif compare_val == "Not Found":
            status = "Only in Base PDF"
        else:
            status = "Different"

        result[key] = {
            "Base Value": base_val,
            "Compare Value": compare_val,
            "Difference": status
        }

    return result

# ✅ Run extraction and comparison
base_params = extract_parameters_with_position(base_pdf)
compare_params = extract_parameters_with_position(compare_pdf)
comparison_result = compare_parameters(base_params, compare_params)

# ✅ Save to Excel
df = pd.DataFrame.from_dict(comparison_result, orient="index")
timestamp = time.strftime("%Y%m%d_%H%M%S")
output_filename = f"parameter_comparison_{timestamp}.xlsx"
df.to_excel(output_filename)

print(f"✅ Comparison completed and saved to {output_filename}")
''''