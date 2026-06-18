# llm_fallback.py
# When rule engine fails to classify a product
# this file calls Claude API to get L1, L2, L3

import anthropic
import json
import re
from config import ANTHROPIC_API_KEY, LLM_MODEL, LLM_MAX_TOKENS

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

def classify_with_llm(product_name):

    prompt = f"""You are a product classification expert for an ecommerce platform.

Classify this product into L1, L2, and L3 categories.

Product: {product_name}

Rules:
- L1 is the top level category (example: Feeding, Gear, Toys, Bath, Bedroom, Safety, Diapers, Fashion, School, Outdoor, Pharmacy)
- L2 is the mid level category (example: Bottle Feeding, Strollers & Prams, Car Seats, Soft Toys)
- L3 is the most specific category (example: Bottles & Nipples, Strollers, Plush)

Also give a confidence score between 0.0 and 1.0:
- 0.90 to 1.0  = very clear match
- 0.75 to 0.90 = likely correct
- 0.50 to 0.75 = uncertain
- below 0.50   = guessing

You MUST respond with ONLY a JSON object. No extra text before or after.
Example response:
{{"L1": "Feeding", "L2": "Bottle Feeding", "L3": "Bottles & Nipples", "confidence": 0.95, "reason": "clear baby feeding product"}}"""

    response_text = ""

    try:
        message = client.messages.create(
            model=LLM_MODEL,
            max_tokens=LLM_MAX_TOKENS,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )

        response_text = message.content[0].text.strip()

        # Remove markdown code blocks if Claude adds them
        response_text = response_text.replace("```json", "").replace("```", "").strip()

        # Extract JSON object even if Claude adds extra text
        json_match = re.search(r'\{.*\}', response_text, re.DOTALL)
        if json_match:
            response_text = json_match.group()

        result = json.loads(response_text)

        return (
            result.get("L1", "Unknown"),
            result.get("L2", "Unknown"),
            result.get("L3", "Unknown"),
            float(result.get("confidence", 0.75)),
            "llm"
        )

    except Exception as e:
        print(f"LLM error for '{product_name}': {e}")
        print(f"Raw response: '{response_text}'")
        return (None, None, None, 0.0, "failed")