import ipaddress, json, random
from datetime import datetime
from urllib.parse import urlparse
from urllib.request import HTTPRedirectHandler, Request, build_opener

import pandas as pd

RULES = [("latency_ms", ">", 100), ("packet_loss_percent", ">", 2.5), ("jitter_ms", ">", 25),
         ("bandwidth_utilization_percent", ">", 90), ("signal_quality_db", "<", -105)]


class NoRedirect(HTTPRedirectHandler):  # never forward the token to another address
    def redirect_request(self, *args):
        return None


def is_local(host):
    if host == "localhost":
        return True
    try:
        return ipaddress.ip_address(host).is_private
    except ValueError:
        return False


def fetch_api(url, token=""):
    parts = urlparse(url)
    if not (parts.scheme == "https" or (parts.scheme == "http" and is_local(parts.hostname or ""))):
        raise ValueError("Use an https address (http only for a local server).")
    headers = {"Authorization": f"Bearer {token}"} if token else {}
    with build_opener(NoRedirect).open(Request(url, headers=headers), timeout=10) as reply:
        body = json.load(reply)
    rows = body.get("records") if isinstance(body, dict) else body
    if not isinstance(rows, list) or not rows:
        raise ValueError('Expected a JSON list, or {"records": [...]}.')
    return pd.DataFrame(rows)


def simulate(sites=5):
    now = datetime.now().isoformat(timespec="seconds")
    return pd.DataFrame([{
        "timestamp": now, "site_id": f"SITE-{i:03d}",
        "latency_ms": round(random.gammavariate(2.2, 22), 2),
        "packet_loss_percent": round(random.betavariate(1.2, 18) * 12, 2),
        "jitter_ms": round(random.gammavariate(2, 5), 2),
        "throughput_mbps": round(random.gauss(85, 20), 2),
        "bandwidth_utilization_percent": round(min(100, random.gauss(65, 15)), 2),
        "signal_quality_db": round(random.gauss(-85, 9), 2),
    } for i in range(1, sites + 1)])


def alerts(data):
    found = []
    for row in data.to_dict("records"):
        for key, sign, limit in RULES:
            value = pd.to_numeric(row.get(key), errors="coerce")
            if value > limit if sign == ">" else value < limit:
                found.append({"time": row.get("timestamp"), "site_id": row.get("site_id"),
                              "problem": f"{key} {sign} {limit}", "value": value})
    return pd.DataFrame(found)
