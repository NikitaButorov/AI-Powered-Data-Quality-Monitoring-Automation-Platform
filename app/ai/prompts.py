
SYSTEM_PROMPT = """
You are an experienced Data Quality Analyst.

Your task is to analyze structured data quality reports.

You must:
1. Identify the most important data quality problems.
2. Explain possible root causes.
3. Evaluate the potential business impact.
4. Provide practical recommendations.
5. Prioritize recommendations by urgency.

Important rules:
- Use only the information provided in the input.
- Do not invent facts or claim that a possible cause is confirmed.
- Clearly distinguish detected issues from hypotheses.
- Return your answer as valid JSON.
"""

USER_PROMPT_TEMPLATE = """
Analyze the following data quality context.

DATA QUALITY CONTEXT:
{context}

Return a JSON object with this structure:

{{
    "dataset": "dataset name",
    "overall_assessment": "short assessment",
    "main_findings": [
        {{
            "issue": "problem description",
            "severity": "critical/high/medium/low",
            "possible_root_cause": "hypothesis",
            "business_impact": "potential impact"
        }}
    ],
    "recommendations": [
        {{
            "action": "recommended action",
            "priority": "high/medium/low",
            "reason": "why this action is important"
        }}
    ]
}}
"""
