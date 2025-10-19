# huggingface_pdf_extractor.py

import os
import re
import fitz  # PyMuPDF
import pandas as pd
import torch
from transformers import pipeline
from sentence_transformers import SentenceTransformer, util

# Force CPU mode
os.environ["CUDA_VISIBLE_DEVICES"] = ""

# === INPUT CONFIGURATION ===
PDF_PATH = "C:\\Users\\egaut\\Downloads\\hikvision cctv color camera specs.pdf"  # Replace with your full path
SECTION_HEADINGS = {"Camera", "Menu", "Interface", "General", "Video", "Function", "Power", "Audio"}

# === STEP 1: Extract lines from the PDF ===
def extract_pdf_lines(pdf_path):
    doc = fitz.open(pdf_path)
    lines = []
    for page in doc:
        lines += [line.strip() for line in page.get_text().split("\n") if line.strip()]
    return lines

# === STEP 2: Group lines into sections ===
def group_by_sections(lines):
    grouped = {}
    current = "Uncategorized"
    for line in lines:
        if line in SECTION_HEADINGS:
            current = line
        grouped.setdefault(current, []).append(line)
    return grouped

# === STEP 3: Extract key-value pairs using rule + token classification ===
def extract_key_value_pairs(lines, classifier):
    entries = []
    for line in lines:
        if ":" in line:
            parts = line.split(":", 1)
            key, value = parts[0].strip(), parts[1].strip()
            entries.append((key, value))
        else:
            key = value = ""
            tokens = classifier(line)
            for token in tokens:
                word = token["word"].replace("▁", "").replace("Ġ", "")
                label = token.get("entity", token.get("entity_group", ""))
                if "ORG" in label or "MISC" in label:
                    key += " " + word
                elif "PER" in label or "LOC" in label:
                    value += " " + word
            if key and value:
                entries.append((key.strip(), value.strip()))
    return entries

# === STEP 4: Compute semantic similarity between entries ===
def compute_similarity(entries, model):
    pairs = []
    sentences = [f"{k}: {v}" for k, v in entries]
    embeddings = model.encode(sentences, convert_to_tensor=True)
    for i in range(len(sentences)):
        for j in range(i + 1, len(sentences)):
            sim = float(util.pytorch_cos_sim(embeddings[i], embeddings[j]))
            if sim > 0.9:
                pairs.append((sentences[i], sentences[j], round(sim, 4)))
    return pairs

# === STEP 5: Summarize using BART ===
def summarize_section(entries, summarizer):
    input_text = "\n".join([f"{k}: {v}" for k, v in entries])
    chunks = [input_text[i:i+900] for i in range(0, len(input_text), 900)]
    summary = ""
    for chunk in chunks:
        res = summarizer(chunk, max_length=130, min_length=20, do_sample=False)
        summary += res[0]["summary_text"] + " "
    return summary.strip()

# === MAIN EXECUTION ===
def run_pipeline(pdf_path):
    print("🔁 Loading Hugging Face models...")
    classifier = pipeline("token-classification", model="dslim/bert-base-NER", aggregation_strategy="simple", device=-1)
    similarity_model = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")
    summarizer = pipeline("summarization", model="facebook/bart-large-cnn", device=-1)

    print("📄 Reading PDF...")
    lines = extract_pdf_lines(pdf_path)
    sections = group_by_sections(lines)

    structured_data = []
    summaries = []
    similarities = []

    for section, content in sections.items():
        print(f"🔍 Processing section: {section}")
        kv_pairs = extract_key_value_pairs(content, classifier)
        structured_data += [(section, k, v) for k, v in kv_pairs]

        if kv_pairs:
            summary = summarize_section(kv_pairs, summarizer)
            summaries.append((section, summary))

            sim = compute_similarity(kv_pairs, similarity_model)
            similarities += [(section, a, b, s) for a, b, s in sim]

    print("💾 Saving output to Excel...")
    save_results_to_excel(structured_data, summaries, similarities)

# === SAVE TO EXCEL ===
def save_results_to_excel(data, summaries, similarities):
    timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"huggingface_pdf_output_{timestamp}.xlsx"

    with pd.ExcelWriter(output_file, engine="openpyxl") as writer:
        pd.DataFrame(data, columns=["Section", "Parameter", "Value"]).to_excel(writer, sheet_name="Parameters", index=False)
        pd.DataFrame(summaries, columns=["Section", "Summary"]).to_excel(writer, sheet_name="Summaries", index=False)
        if similarities:
            pd.DataFrame(similarities, columns=["Section", "Entry A", "Entry B", "Similarity"]).to_excel(writer, sheet_name="Similar Entries", index=False)

    print(f"✅ Done! File saved: {output_file}")

# === RUN IT ===
if __name__ == "__main__":
    run_pipeline(PDF_PATH)
