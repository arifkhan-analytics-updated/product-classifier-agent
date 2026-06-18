import os

# ── Paths ──────────────────────────────────────────
BASE_DIR    = r"C:\Users\Arif\sku-agent"
INPUT_DIR   = os.path.join(BASE_DIR, "input")
OUTPUT_DIR  = os.path.join(BASE_DIR, "output")
LOG_DIR     = os.path.join(BASE_DIR, "logs")

# ── Anthropic API ───────────────────────────────────
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "your-api-key-here")

# ── Classification Settings ─────────────────────────
CONFIDENCE_RULE = 0.99   # confidence score for rule engine matches
CONFIDENCE_LLM  = 0.75   # confidence score for LLM matches
CONFIDENCE_FAIL = 0.0    # confidence score when nothing matches

# ── Model ───────────────────────────────────────────
# LLM_MODEL       = "claude-sonnet-4-6"
LLM_MODEL       = "claude-haiku-4-5-20251001" #cost effective
LLM_MAX_TOKENS  = 200