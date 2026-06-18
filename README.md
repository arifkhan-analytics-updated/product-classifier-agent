# SKU Auto-Classifier Agent

An AI-powered automation agent that automatically classifies product SKUs into L1/L2/L3 categories using a hybrid rule-based + LLM approach.

Built by Arif Khan — BI & Analytics Engineer with 8 years of ecommerce data experience.

---

## The Problem

In ecommerce, every product needs L1/L2/L3 categories to appear in the right place on the website. Without categories:
- Products don't show in search
- Filters don't work
- Catalog team spends days manually tagging thousands of SKUs

## The Solution

This agent automates the entire process:
- Watches a folder for new CSV files automatically
- Detects SKUs with missing categories
- Classifies using a rule engine first (fast, free)
- Falls back to Claude AI for unknown products
- Saves enriched output with confidence scores
- Logs every run with metrics

---

## Results on Sample Data

| Metric | Result |
|---|---|
| Total SKUs | 50 |
| Coverage Rate | 100% |
| Classified by Rules | 41 (82%) |
| Classified by LLM | 9 (18%) |
| Failed | 0 |

---

## Architecture
New CSV dropped into input/

↓

watcher.py detects new file automatically

↓

main.py orchestrates the pipeline

↓

rule_engine.py reads rules.csv (brand + keyword matching)

↓ if unmatched

llm_fallback.py calls Claude API

↓

Enriched CSV saved to output/

Run log saved to logs/

---

## Why Rules + LLM Together?

| Approach | Cost | Speed | Coverage |
|---|---|---|---|
| Rules only | Free | Instant | ~82% |
| LLM only | Paid per call | Slower | ~95% |
| Rules + LLM | Near zero | Fast | 100% |

Rule engine handles known brands and keywords for free. LLM handles everything else. Best of both worlds.

---

## Tech Stack

- Python 3.13
- Anthropic Claude API (claude-sonnet-4-6)
- Pandas
- Watchdog
- CSV-based rule engine (editable in Excel)

---

## How to Run

### 1. Clone the repo
```bash
git clone https://github.com/arifkhan-analytics-updated/sku-agent.git
cd sku-agent
```

### 2. Install dependencies
```bash
pip install pandas openpyxl anthropic watchdog
```

### 3. Add your API key
Open config.py and replace:
```python
ANTHROPIC_API_KEY = "your-api-key-here"
```

### 4. Run the agent
```bash
python watcher.py
```

### 5. Drop a CSV into the input folder
The agent wakes up automatically and classifies it.

---

## Input Format

CSV file with these columns:

L1, L2, L3 can be empty — the agent fills them in.

---

## Output Format

Same CSV with filled categories plus two new columns:

| Column | Example |
|---|---|
| confidence | 0.99 (rule) or 0.75 (llm) |
| method | rule / llm / failed |

---

## Adding New Rules

Open rules.csv in Excel. Add a new row:

| keyword | brand | L1 | L2 | L3 |
|---|---|---|---|---|
| bottle | mynewbrand | Feeding | Bottle Feeding | Bottles & Nipples |

Save. No coding needed. Agent picks it up on next run.

---

## Built By

**Arif Khan** — BI & Analytics Engineer 
https://www.linkedin.com/in/arif0503/

