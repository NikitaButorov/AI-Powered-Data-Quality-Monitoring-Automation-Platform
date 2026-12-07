from app.quality.checks import (
    check_missing_values,
    check_duplicates,
    check_invalid_emails,
    check_negative_quantities,
    check_order_totals,
)


RULE_REGISTRY = {
    "missing_values": check_missing_values,
    "duplicate_rows": check_duplicates,
    "invalid_email": check_invalid_emails,
    "negative_quantity": check_negative_quantities,
    "incorrect_order_total": check_order_totals,
}


def execute_rule(
    rule_config: dict,
    df,
    id_column: str,
):
    rule_name = rule_config["name"]

    if rule_name not in RULE_REGISTRY:
        raise ValueError(
            f"Unknown quality rule: {rule_name}"
        )

    check_function = RULE_REGISTRY[rule_name]

    parameters = {
        key: value
        for key, value in rule_config.items()
        if key not in {
            "name",
            "enabled",
            "severity",
        }
    }

    issues = check_function(
        df,
        id_column,
        **parameters,
    )

    configured_severity = rule_config.get("severity")

    if configured_severity:
        for issue in issues:
            issue.severity = configured_severity

    return issues