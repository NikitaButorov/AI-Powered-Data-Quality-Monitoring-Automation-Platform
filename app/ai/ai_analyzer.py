
import json
import os
from pathlib import Path

from dotenv import load_dotenv
from openai import OpenAI

from app.ai.prompts import SYSTEM_PROMPT, USER_PROMPT_TEMPLATE


# --------------------------------------------------
# Configuration
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

load_dotenv(PROJECT_ROOT / ".env")

API_KEY = os.getenv("OPENAI_API_KEY")
MODEL = os.getenv("OPENAI_MODEL")

if not API_KEY:
    raise ValueError(
        "OPENAI_API_KEY is missing. Check your .env file."
    )

if not MODEL:
    raise ValueError(
        "OPENAI_MODEL is missing. Check your .env file."
    )

client = OpenAI(api_key=API_KEY)


# --------------------------------------------------
# AI Analysis
# --------------------------------------------------

def analyze_quality_context(context: dict) -> dict:
    """
    Sends data quality context to OpenAI and returns
    a structured AI analysis.
    """

    context_json = json.dumps(
        context,
        indent=4,
        ensure_ascii=False
    )

    user_prompt = USER_PROMPT_TEMPLATE.format(
        context=context_json
    )

    print(f"Sending context to OpenAI model: {MODEL}")

    response = client.responses.create(
        model=MODEL,
        instructions=SYSTEM_PROMPT,
        input=user_prompt,
        text={
            "format": {
                "type": "json_object"
            }
        },
        max_output_tokens=2500
    )

    response_text = response.output_text

    if not response_text:
        raise ValueError("OpenAI returned an empty response.")

    try:
        analysis = json.loads(response_text)
    except json.JSONDecodeError as error:
        raise ValueError(
            f"OpenAI returned invalid JSON: {error}"
        ) from error

    # Extract token usage
    usage = response.usage

    usage_info = {
        "input_tokens": usage.input_tokens,
        "output_tokens": usage.output_tokens,
        "total_tokens": usage.total_tokens
    }

    analysis["usage"] = usage_info

    return analysis


# --------------------------------------------------
# Save AI Analysis
# --------------------------------------------------

def save_ai_analysis(
    analysis: dict,
    output_path: str = "data/reports/ai_analysis.json"
) -> None:
    """
    Saves the AI analysis report as a JSON file.
    """

    path = PROJECT_ROOT / output_path

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with path.open("w", encoding="utf-8") as file:
        json.dump(
            analysis,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"\nAI analysis saved to: {path}")


# --------------------------------------------------
# Cost Estimation
# --------------------------------------------------

def estimate_api_cost(usage: dict) -> float:
    """
    Estimates API cost using the configured model's
    standard token prices.

    Update these prices if the model pricing changes.
    """

    input_price_per_million = 4.00
    output_price_per_million = 18.00

    input_cost = (
        usage["input_tokens"]
        / 1_000_000
        * input_price_per_million
    )

    output_cost = (
        usage["output_tokens"]
        / 1_000_000
        * output_price_per_million
    )

    return round(input_cost + output_cost, 6)
