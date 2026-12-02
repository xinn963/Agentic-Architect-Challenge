def route_email(
    contact_count,
    data_loss,
    service_outage,
    security_breach,
    risk_uncertain=False
):
    reasons = []

    if data_loss:
        reasons.append("Data loss")

    if service_outage:
        reasons.append("Service outage")

    if security_breach:
        reasons.append("Security breach")

    if contact_count > 3:
        reasons.append("More than 3 contacts in 7 days")

    if risk_uncertain:
        reasons.append("Uncertain critical risk")

    if reasons:
        return {
            "route": "human",
            "reasons": reasons
        }

    return {
        "route": "ai_processing",
        "reasons": []
    }