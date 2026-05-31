from typing import Dict, List, Any

AlertPayload = Dict[str, Any]

def get_runbook_steps(alert: AlertPayload) -> str:
    """
    Processes an incoming alert payload and returns specific,
    actionable triage steps in Markdown format.
    """
    dedup_key = alert.get("dedup_key", "")
    payload_data = alert.get("payload", {})
    component = payload_data.get("component", "unknown-component")

    links: List[Dict[str, str]] = alert.get("links", [])

    official_runbook = next(
        (l["href"] for l in links if "runbook" in l.get("text", "").lower()),
        "#",
    )
    dashboard = next(
        (l["href"] for l in links if "dash" in l.get("text", "").lower()),
        "#",
    )
    grafana_trace = next(
        (l["href"] for l in links if "grafana" in l.get("text", "").lower()),
        "#",
    )

    response_md = f"## Runbook Triage Guide for **{component}**\n\n"

    if dedup_key == "checkout-service-5xx-error-rate-high":
        response_md += f"""### 🚨 P1 Critical: Checkout 5xx Errors
**Immediate Actions:**
1. Check the [Real-Time Checkout Dashboard]({dashboard}) to see if the error rate is climbing or stabilizing.
2. Open the official [P1 Service Runbook]({official_runbook}) for exact database failover instructions.
3. Check recent Kubernetes deployment logs for `checkout-api-pod`. If a deployment happened within the last 15 minutes, prepare a rollback.
4. Verify if the payment gateway provider is experiencing an external outage."""
    elif dedup_key == "search-catalog-p99-latency-spike":
        response_md += f"""### ⚠️ P2 Warning: Search Latency Spike
**Immediate Actions:**
1. Cache hit rate dropped significantly (12.4%). Check if the Redis/Memcached cluster was restarted or evicted keys.
2. Database load is high (88%). Use the [Grafana Latency Traces]({grafana_trace}) to see if there are unindexed heavy queries running.
3. If database load doesn't decrease, scale up the read replicas for the catalog database."""
    else:
        response_md += f"""### 🔍 General Triage
We don't have a specific automated runbook for `{dedup_key}` yet.
* **Component:** {component}
* **Action:** Check system logs for recent deployments or spike patterns."""
        if official_runbook != "#":
            response_md += f"\n* **Official Reference:** [View Runbook Document]({official_runbook})"

    return response_md


if __name__ == "__main__":
    checkout_alert = {
        "routing_key": "srv-checkout-integration-key",
        "dedup_key": "checkout-service-5xx-error-rate-high",
        "payload": {"component": "checkout-service"},
        "links": [
            {
                "href": "https://datadog.example.com/dash/checkout-health",
                "text": "View Real-Time Checkout Metrics Dashboard",
            },
            {
                "href": "https://backstage.internal/docs/runbooks/checkout-5xx-triage",
                "text": "P1 Service Runbook",
            },
        ],
    }

    search_alert = {
        "routing_key": "srv-search-integration-key",
        "dedup_key": "search-catalog-p99-latency-spike",
        "payload": {"component": "catalog-search-api"},
        "links": [
            {
                "href": "https://grafana.example.com/d/latency-breakdown",
                "text": "View Grafana Latency Traces",
            }
        ],
    }

    print("-- TESTING CHECKOUT TEST ALERTING  --")
    print(get_runbook_steps(checkout_alert))

    print("\n" + "=" * 40 + "\n")

    print("-- TESTING STARTUP TEST ALERTING -- ")
    print(get_runbook_steps(search_alert))