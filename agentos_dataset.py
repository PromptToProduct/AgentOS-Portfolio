"""Bundled synthetic data. Scenario seeds and benchmark tickets are authored separately."""

BENCHMARK_VERSION = 1

SCENARIOS = {
    "hardware": (
        "Laptop battery no longer holds a charge", "The copier is jamming as the printer feeds paper",
        "External monitor flickers when connected", "Dock power supply is failing",
        "Several keyboard keys stick", "Headset microphone produces static",
        "The barcode scanner trigger is broken", "Webcam lens is damaged",
        "Trackpad buttons fail to click", "A cosmetic dent is visible on a decommissioned laptop's metal casing",
        "The SSD reports disk health warnings", "A faulty print roller leaves stripes on copier output",
    ),
    "software": (
        "Spreadsheet application crashes when opening a workbook", "Installing the desktop application returns an error",
        "The calendar application freezes during export", "The document editor stopped saving after an update",
        "A browser extension prevents the page from loading", "The report generator crashes on preview",
        "The code editor hangs when indexing files", "An approved software patch upgrades the document editor during a maintenance window",
        "The mail client freezes while opening an attachment", "The backup program displays a version conflict",
        "Application search stopped working after a patch", "A software license prevents the application from launching",
    ),
    "network": (
        "Wi-Fi disconnects from the access point", "The router loses its uplink",
        "The Ethernet connection keeps dropping", "The VPN tunnel disconnects",
        "Wireless coverage is weak near the meeting rooms", "DNS resolution fails for internal hosts",
        "The switch port drops network packets", "The internet connection has high latency",
        "The guest wireless network is offline", "The branch gateway cannot route traffic",
        "The network link drops during file transfers", "The office subnet loses connectivity intermittently",
    ),
    "other": (
        "A new starter needs standard account access", "Please update the team distribution list",
        "An employee requested a change to their display name", "We need a shared folder permission changed",
        "Our team needs instructions for submitting support tickets", "Please transfer ownership of a shared mailbox",
        "We need an export of the office asset inventory",
        "Dispatch account access was revoked when an administrator removed permissions in error",
        "Please update the help desk contact directory", "We need a meeting room booking permission",
        "A departing employee needs routine account offboarding", "Please confirm the status of our onboarding request",
    ),
    "security": (
        "A phishing message asks staff to share passwords", "Endpoint protection detected malware",
        "Login history shows an unauthorized sign-in", "An unexpected MFA approval request appeared",
        "A confidential file may have been exposed", "A stolen laptop contains sensitive data",
        "A suspicious email attachment triggered an alert", "Credentials were found in a public document",
        "A ransomware alert appeared on the workstation", "Someone reported an account takeover",
        "An unknown device accessed a restricted mailbox", "A fake payment notice asking for login credentials was quarantined",
    ),
    "billing": (
        "An invoice contains a duplicate charge", "The service renewal fee was billed incorrectly",
        "A credit card payment was declined", "The vendor issued the wrong refund amount",
        "A tax line is missing from the invoice", "The subscription was charged after cancellation",
        "A payment receipt shows an unexpected amount", "The billing portal lists an overdue balance",
        "The account was charged for unused seats", "We need a copy of the supplier invoice",
        "The finance team cannot reconcile a payment", "The credit memo was applied to the wrong bill",
    ),
}

IMPACTS = {
    "low": (
        "This is a routine request for next month.",
        "Please log this for the next scheduled review.",
        "It was already quarantined before anyone was affected, so this is for record keeping.",
        "No active work is affected, so this can wait.",
    ),
    "medium": (
        "Work is degraded but an alternative is available.",
        "The team can continue with a workaround, but jobs are handled more slowly.",
        "This affects some tasks but essential work continues.",
        "We can keep working, although it adds a manual step.",
    ),
    "high": (
        "Staff cannot complete essential work and have no workaround.",
        "This is blocking critical operations right now.",
        "The team is unable to continue and needs immediate assistance.",
        "Time-sensitive work has stopped and there is no alternative.",
    ),
}

TRAINING = tuple(
    (f"{scenario}. {wording[index % len(wording)]}", category, priority)
    for category, scenarios in SCENARIOS.items()
    for index, scenario in enumerate(scenarios)
    for priority, wording in IMPACTS.items()
)

HOLDOUT = (
    ("Could support document the resolved incident where a copier left toner streaks?", "hardware", "low", "KB-HW"),
    ("The spare monitor is usable while the main display keeps losing power.", "hardware", "medium", "KB-HW"),
    ("Nobody can take orders because the checkout keyboard has failed and there is no spare.", "hardware", "high", "KB-HW"),
    ("Can you schedule a routine software install on a spare machine?", "software", "low", "KB-SW"),
    ("The application crashes on export but the team can still work with a manual workaround.", "software", "medium", "KB-SW"),
    ("A software crash makes it impossible for staff to complete time-sensitive work.", "software", "high", "KB-SW"),
    ("Please log the old wireless connectivity issue at the scheduled review.", "network", "low", "KB-NET"),
    ("Wi-Fi drops on the second floor, but staff can continue over Ethernet.", "network", "medium", "KB-NET"),
    ("The branch router is offline and all essential operations have stopped.", "network", "high", "KB-NET"),
    ("Please arrange routine onboarding permissions for the next intake.", "other", "low", "KB-REQ"),
    ("Wrong folder permissions slow us down, but we can use a shared copy to continue.", "other", "medium", "KB-REQ"),
    ("Please restore account access immediately. The locked account is blocking critical work.", "other", "high", "KB-REQ"),
    ("Please file a record of last month's resolved phishing email.", "security", "low", "KB-SEC"),
    ("A suspicious attachment triggered an alert. A workaround lets the team continue on other devices.", "security", "medium", "KB-SEC"),
    ("A payroll invoice email is phishing for credentials and critical work has stopped.", "security", "high", "KB-SEC"),
    ("Please send this month's subscription invoice for routine record keeping.", "billing", "low", "KB-BILL"),
    ("The refund appears twice on the card statement. Finance can still reconcile other payments.", "billing", "medium", "KB-BILL"),
    ("A declined payment is blocking essential operations. Our supplier froze deliveries and there is no alternative.", "billing", "high", "KB-BILL"),
)
