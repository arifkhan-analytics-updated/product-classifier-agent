# rule_engine.py
# Reads rules from rules.csv and classifies product names
# To add new rules — just edit rules.csv, no coding needed

import pandas as pd

def load_rules(rules_path="rules.csv"):
    df = pd.read_csv(rules_path)
    df = df.fillna("")
    return df

def classify(product_name, rules_df):
    name = product_name.lower().strip()

    for _, row in rules_df.iterrows():
        keyword = str(row["keyword"]).lower().strip()
        brand   = str(row["brand"]).lower().strip()

        keyword_match = (keyword == "") or (keyword in name)
        brand_match   = (brand == "")   or (brand in name)

        if keyword_match and brand_match and not (keyword == "" and brand == ""):
            return (
                str(row["L1"]),
                str(row["L2"]),
                str(row["L3"]),
                0.99,
                "rule"
            )

    return (None, None, None, 0.0, "unmatched")