# main.py
# The brain of the SKU Auto-Classifier Agent
# Reads input CSV, classifies missing categories, saves output

import pandas as pd
import os
from datetime import datetime
from rule_engine import load_rules, classify
from llm_fallback import classify_with_llm
from config import INPUT_DIR, OUTPUT_DIR, LOG_DIR

def update_rules_with_llm_results(df, rules_path="rules.csv"):
    llm_rows = df[df["method"] == "llm"].copy()
    if llm_rows.empty:
        return
    existing_rules = pd.read_csv(rules_path).fillna("")
    new_rules = []
    for _, row in llm_rows.iterrows():
        if float(row["confidence"]) < 0.75:
            continue
        product_name = str(row["product_name"]).lower().strip()
        words = product_name.split()
        keyword = words[0] if len(words[0]) > 3 else (words[1] if len(words) > 1 else words[0])
        already_exists = any(
            (existing_rules["keyword"].str.lower() == keyword) &
            (existing_rules["L1"] == str(row["L1"]))
        )
        if not already_exists:
            new_rules.append({
                "keyword": keyword,
                "brand": "",
                "L1": row["L1"],
                "L2": row["L2"],
                "L3": row["L3"]
            })
            print(f"  Auto-learned: '{keyword}' → {row['L1']} / {row['L2']} / {row['L3']}")
    if new_rules:
        new_df = pd.DataFrame(new_rules)
        updated = pd.concat([existing_rules, new_df], ignore_index=True)
        updated.to_csv(rules_path, index=False)
        print(f"\n  {len(new_rules)} new rules added to rules.csv")

def process_file(filepath):
    print(f"\n{'='*50}")
    print(f"SKU AUTO-CLASSIFIER AGENT")
    print(f"{'='*50}")
    print(f"Processing: {filepath}")
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*50}\n")

    # ── Load Rules ──────────────────────────────────
    print("Loading rules from rules.csv...")
    rules_df = load_rules()
    print(f"Loaded {len(rules_df)} rules\n")

    # ── Load Input File ─────────────────────────────
    df = pd.read_csv(filepath)
    total = len(df)
    print(f"Total SKUs found: {total}")

    # ── Find rows missing categories ─────────────────
    missing = df[
        df["L1"].isna() | df["L2"].isna() | df["L3"].isna() |
        (df["L1"] == "") | (df["L2"] == "") | (df["L3"] == "")
    ].copy()
    print(f"SKUs missing categories: {len(missing)}\n")

    # ── Add result columns ───────────────────────────
    df["confidence"] = None
    df["method"]     = None
    df["reason"]     = None
    df["status"]     = None

    # ── Classify each missing row ────────────────────
    rule_count      = 0
    llm_count       = 0
    failed_count    = 0

    print("Classifying SKUs...\n")

    for idx, row in missing.iterrows():
        product_name = str(row["product_name"])

        # Pass 1 — Rule Engine
        l1, l2, l3, confidence, method = classify(product_name, rules_df)

        # Pass 2 — LLM Fallback
        if method == "unmatched":
            print(f"  Rule miss → LLM: {product_name}")
            l1, l2, l3, confidence, method = classify_with_llm(product_name)

        # Update dataframe
        if l1:
            df.at[idx, "L1"]         = l1
            df.at[idx, "L2"]         = l2
            df.at[idx, "L3"]         = l3
            df.at[idx, "confidence"] = confidence
            df.at[idx, "method"]     = method

            if method == "rule":
                rule_count += 1
            elif method == "llm":
                llm_count += 1
            
            # Status based on confidence
            if confidence >= 0.95:
                df.at[idx, "status"] = "auto_approved"
            elif confidence >= 0.75:
                df.at[idx, "status"] = "approved_review"
            elif confidence >= 0.50:
                df.at[idx, "status"] = "hold_for_review"
            else:
                df.at[idx, "status"] = "rejected"

            df.at[idx, "reason"] = "keyword+brand match" if method == "rule" else "llm classified"

        else:
            df.at[idx, "confidence"] = 0.0
            df.at[idx, "method"]     = "failed"
            failed_count += 1
            print(f"  FAILED: {product_name}")

    # ── Save Output ──────────────────────────────────
    timestamp   = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = os.path.join(OUTPUT_DIR, f"classified_{timestamp}.csv")
    df.to_csv(output_file, index=False)
    print(f"\nOutput saved to: {output_file}")

    # ── Summary Report ───────────────────────────────
    print(f"\n{'='*50}")
    print(f"CLASSIFICATION SUMMARY")
    print(f"{'='*50}")
    print(f"Total SKUs        : {total}")
    print(f"Missing categories: {len(missing)}")
    print(f"Classified by rule: {rule_count}")
    print(f"Classified by LLM : {llm_count}")
    print(f"Failed            : {failed_count}")
    print(f"Coverage rate     : {round((rule_count + llm_count) / len(missing) * 100, 1)}%")
    print(f"Rule hit rate     : {round(rule_count / len(missing) * 100, 1)}%")
    print(f"LLM hit rate      : {round(llm_count / len(missing) * 100, 1)}%")
    print(f"{'='*50}\n")

    # ── Save Log ─────────────────────────────────────
    log_file = os.path.join(LOG_DIR, f"log_{timestamp}.txt")
    with open(log_file, "w") as f:
        f.write(f"Run timestamp     : {timestamp}\n")
        f.write(f"Input file        : {filepath}\n")
        f.write(f"Total SKUs        : {total}\n")
        f.write(f"Missing categories: {len(missing)}\n")
        f.write(f"Classified by rule: {rule_count}\n")
        f.write(f"Classified by LLM : {llm_count}\n")
        f.write(f"Failed            : {failed_count}\n")
        f.write(f"Coverage rate     : {round((rule_count + llm_count) / len(missing) * 100, 1)}%\n")
    print("\nRunning auto-learning...")
    update_rules_with_llm_results(df)

    return output_file

if __name__ == "__main__":
    input_file = os.path.join(INPUT_DIR, "sample_input.csv")
    process_file(input_file)