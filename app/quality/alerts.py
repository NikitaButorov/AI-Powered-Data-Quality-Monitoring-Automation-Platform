
def evaluate_quality_alerts(
    quality_score: float,
    previous_score: float | None,
    config: dict,
) -> list[dict]:

    alerts = []

    thresholds = config["quality_thresholds"]

    warning_threshold = thresholds["warning"]
    critical_threshold = thresholds["critical"]

    degradation_threshold = config["degradation_threshold"]

    # Check current quality score
    if quality_score < critical_threshold:
        alerts.append({
            "level": "CRITICAL",
            "message": (
                f"Quality score is critically low: "
                f"{quality_score:.1f}"
            ),
        })

    elif quality_score < warning_threshold:
        alerts.append({
            "level": "WARNING",
            "message": (
                f"Quality score is below the target: "
                f"{quality_score:.1f}"
            ),
        })

    # Check historical degradation
    if previous_score is not None:

        difference = quality_score - previous_score

        if difference <= -degradation_threshold:
            alerts.append({
                "level": "DEGRADED",
                "message": (
                    f"Quality score decreased by "
                    f"{abs(difference):.1f} points."
                ),
            })

    return alerts
