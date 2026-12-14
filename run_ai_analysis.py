
import json
from pathlib import Path

from app.ai.ai_analyzer import (
    analyze_quality_context,
    save_ai_analysis,
    estimate_api_cost
)


PROJECT_ROOT = Path(__file__).resolve().parent

CONTEXT_PATH = PROJECT_ROOT / "data" / "reports" / "ai_context.json"


def main():

    print("=" * 60)
    print("AI-POWERED DATA QUALITY ANALYSIS")
    print("=" * 60)

    # 1. Load quality context
    if not CONTEXT_PATH.exists():
        raise FileNotFoundError(
            f"Context file not found: {CONTEXT_PATH}"
        )

    with CONTEXT_PATH.open("r", encoding="utf-8") as file:
        context = json.load(file)

    print(f"Dataset: {context['dataset']}")
    print(f"Quality Score: {context['quality_score']}")
    print(f"Status: {context['status']}")

    # 2. Run AI analysis
    print("\nSending request to OpenAI...")

    analysis = analyze_quality_context(context)

    # 3. Save analysis
    save_ai_analysis(analysis)

    # 4. Calculate estimated API cost
    usage = analysis["usage"]
    estimated_cost = estimate_api_cost(usage)

    # 5. Display results
    print("\n" + "=" * 60)
    print("AI ANALYSIS RESULTS")
    print("=" * 60)

    print("\nOverall Assessment:")
    print(analysis.get("overall_assessment", "N/A"))

    print("\nMain Findings:")

    for index, finding in enumerate(
        analysis.get("main_findings", []), start=1
    ):
        print(f"\n{index}. {finding.get('issue')}")
        print(f"   Severity: {finding.get('severity')}")
        print(
            f"   Possible Root Cause: "
            f"{finding.get('possible_root_cause')}"
        )
        print(
            f"   Business Impact: "
            f"{finding.get('business_impact')}"
        )

    print("\nRecommendations:")

    for index, recommendation in enumerate(
        analysis.get("recommendations", []), start=1
    ):
        print(f"\n{index}. {recommendation.get('action')}")
        print(f"   Priority: {recommendation.get('priority')}")
        print(f"   Reason: {recommendation.get('reason')}")

    print("\n" + "=" * 60)
    print("API USAGE")
    print("=" * 60)

    print(f"Input tokens: {usage['input_tokens']}")
    print(f"Output tokens: {usage['output_tokens']}")
    print(f"Total tokens: {usage['total_tokens']}")
    print(f"Estimated cost: ${estimated_cost:.6f}")

    print("\nAI analysis completed successfully!")


if __name__ == "__main__":
    main()
