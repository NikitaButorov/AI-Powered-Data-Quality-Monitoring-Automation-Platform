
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

def _validate_analysis(context: dict, analysis: dict) -> None:
    """
    Validates AI output against the original Data Quality Engine context.
    Raises ValueError if the response does not match the source data.
    """

    # 1. Check the general response structure
    required_top_level = {
        "dataset",
        "overall_assessment",
        "main_findings",
        "recommendations"
    }

    missing_fields = required_top_level - analysis.keys()

    if missing_fields:
        raise ValueError(
            f"AI response is missing fields: {sorted(missing_fields)}"
        )

    if not isinstance(analysis["main_findings"], list):
        raise ValueError("main_findings must be a list.")

    if not isinstance(analysis["recommendations"], list):
        raise ValueError("recommendations must be a list.")

    # 2. Build the authoritative issue_type -> severity mapping
    expected_issues = {}

    for issue in context.get("issues", []):
        issue_type = issue.get("issue_type")
        severity = issue.get("severity")

        if not issue_type or not severity:
            raise ValueError(
                "Input context contains an issue without issue_type or severity."
            )

        if issue_type in expected_issues:
            raise ValueError(
                f"Duplicate issue_type in input context: {issue_type}"
            )

        expected_issues[issue_type] = severity

    # 3. Check every AI finding
    actual_issue_types = []

    required_finding_fields = {
        "issue_type",
        "issue",
        "severity",
        "confirmed_facts",
        "possible_root_causes",
        "business_impact",
        "example_analysis"
    }

    for finding in analysis["main_findings"]:

        if not isinstance(finding, dict):
            raise ValueError("Each main finding must be a JSON object.")

        missing = required_finding_fields - finding.keys()

        if missing:
            raise ValueError(
                f"Finding is missing fields: {sorted(missing)}"
            )

        issue_type = finding["issue_type"]
        actual_issue_types.append(issue_type)

        if issue_type not in expected_issues:
            raise ValueError(
                f"AI returned an unknown issue_type: {issue_type}"
            )

        expected_severity = expected_issues[issue_type]
        actual_severity = finding["severity"]

        if actual_severity != expected_severity:
            raise ValueError(
                f"Severity mismatch for '{issue_type}': "
                f"expected '{expected_severity}', "
                f"received '{actual_severity}'."
            )

        if not isinstance(finding["confirmed_facts"], list):
            raise ValueError(
                f"confirmed_facts must be a list for '{issue_type}'."
            )

        if not isinstance(finding["possible_root_causes"], list):
            raise ValueError(
                f"possible_root_causes must be a list for '{issue_type}'."
            )

        if not isinstance(finding["example_analysis"], list):
            raise ValueError(
                f"example_analysis must be a list for '{issue_type}'."
            )

    # 4. Check for duplicate or missing findings
    if len(actual_issue_types) != len(set(actual_issue_types)):
        raise ValueError("AI returned duplicate issue_type findings.")

    expected_types = set(expected_issues)
    actual_types = set(actual_issue_types)

    if expected_types != actual_types:
        missing = expected_types - actual_types
        extra = actual_types - expected_types

        raise ValueError(
            f"Finding categories do not match input context. "
            f"Missing: {sorted(missing)}. "
            f"Extra: {sorted(extra)}."
        )

    # 5. Check recommendation structure
    required_recommendation_fields = {
        "action",
        "priority",
        "reason"
    }

    for recommendation in analysis["recommendations"]:

        if not isinstance(recommendation, dict):
            raise ValueError(
                "Each recommendation must be a JSON object."
            )

        missing = (
            required_recommendation_fields - recommendation.keys()
        )

        if missing:
            raise ValueError(
                f"Recommendation is missing fields: {sorted(missing)}"
            )

    print("AI response validation passed.")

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
        max_output_tokens=5000
    )

    # Check whether the model completed its response
    if response.status != "completed":
        details = getattr(response, "incomplete_details", None)
        reason = getattr(details, "reason", "unknown")

        raise RuntimeError(
            f"OpenAI response was not completed. "
            f"Status: {response.status}. "
            f"Reason: {reason}. "
            f"Try increasing max_output_tokens if the "
            f"reason is max_output_tokens."
        )

    response_text = response.output_text

    if not response_text:
        raise ValueError("OpenAI returned an empty response.")

    try:
        analysis = json.loads(response_text)

    except json.JSONDecodeError as error:
        # Save invalid response for debugging
        debug_path = (
            PROJECT_ROOT
            / "data"
            / "reports"
            / "ai_response_debug.txt"
        )

        debug_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        debug_path.write_text(
            response_text,
            encoding="utf-8"
        )

        raise ValueError(
            f"OpenAI returned invalid JSON: {error}. "
            f"Raw response saved to: {debug_path}"
        ) from error

    # Validate AI output against the original context
    _validate_analysis(context, analysis)
    
    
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
