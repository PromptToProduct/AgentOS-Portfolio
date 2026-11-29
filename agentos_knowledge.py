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


# Common words are ignored so that unrelated references cannot win on words like "the" or "to".
FILLER = frozenset("""a about after again all also am an and any are as at be been before being but by can could did do
does for from get got had has have he her his how i if in into is it its just me my no not of on or our out over please she
so some still than that the their them then there these they this those to too up us was we were what when where which while
who will with would you your""".split())


def retrieve(ticket, limit=2):
    query = terms(ticket) - FILLER
    scored = [(len(query & (terms(text) - FILLER)), key) for key, text in REFERENCES.items()]
    return [(key, REFERENCES[key]) for score, key in sorted(scored, key=lambda item: (-item[0], item[1]))[:limit] if score]
