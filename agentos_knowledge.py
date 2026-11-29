"""Approved synthetic help-desk references for the local demo."""
import re

REFERENCES = {
    "KB-NET": "Wi-Fi wireless router connectivity offline. Check airplane mode and determine whether other devices can connect.",
    "KB-HW": "Monitor keyboard printer hardware cable power. Check the cable and power indicator before escalating.",
    "KB-SW": "Application software crash update install error. Record the error message and check whether a restart helps.",
    "KB-REQ": "Routine access request account permissions onboarding. Confirm the request with the designated reviewer.",
    "KB-SEC": "Phishing credentials malware unauthorized access suspicious attachment alert. Refer suspected compromise to the security reviewer.",
    "KB-BILL": "Invoice billing payment refund subscription card charge. Ask the billing reviewer to verify the discrepancy.",
}


def terms(text):
    return set(re.findall(r"[a-z0-9]+", text.lower()))


def retrieve(ticket, limit=2):
    query = terms(ticket)
    scored = [(len(query & terms(text)), key) for key, text in REFERENCES.items()]
    return [(key, REFERENCES[key]) for score, key in sorted(scored, key=lambda item: (-item[0], item[1]))[:limit] if score]
