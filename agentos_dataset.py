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

EVERYDAY_SCENARIOS = {
    "hardware": (
        "My laptop will not turn on", "The printer on our floor is out of order",
        "My monitor shows no picture", "The desk phone handset is broken",
        "My headphones stopped working", "The tablet screen is cracked",
        "The projector bulb has burned out", "The scanner at the front desk stopped scanning",
        "My charger cable is frayed", "The keyboard is missing keys",
        "The computer makes a loud grinding noise", "The mouse cursor jumps around",
    ),
    "software": (
        "The app keeps crashing when I open it", "I get an error message every time I save",
        "The program is very slow to load", "An update broke the reporting tool",
        "I need a program installed on my computer", "Please uninstall an old application",
        "The app shows a license expired message", "My email program will not sync",
        "The video meeting app freezes", "The website form throws an error",
        "A plugin stopped working after the update", "The spreadsheet formulas are not calculating",
    ),
    "network": (
        "The internet is down in our office", "Wi-Fi keeps dropping on my laptop",
        "I cannot reach the shared drive", "The network is very slow today",
        "Video calls keep cutting out", "The VPN will not connect from home",
        "Our cable modem lights are off", "A network cable is unplugged in the meeting room",
        "The office firewall blocks a website we need", "We need an extra network port installed",
        "The wireless signal is weak in the break room", "Remote staff cannot connect to office systems",
    ),
    "other": (
        "Please set up an account for a new hire", "Our team needs a new distribution group",
        "Can someone explain how to request equipment", "I need permission to approve requests",
        "Please move a user to a different department group", "A manager needs delegate access to a mailbox",
        "We need a list of who has access to the project site", "Please reset my access to the booking system",
        "A staff member is leaving and needs their access removed", "We need training on using the help desk portal",
        "Please change the owner of a shared team space", "I was locked out of the approval workflow",
    ),
    "security": (
        "I clicked a link in a suspicious email", "Someone signed in to my account without permission",
        "My password was posted somewhere public", "I received a scam message pretending to be the help desk",
        "Antivirus flagged a file on my computer", "Unknown login alerts keep arriving",
        "A laptop with company data was lost", "An attacker is sending emails from a staff account",
        "Someone asked me for my login code by phone", "A fake invoice email asked staff to type in their password",
        "A user entered credentials on a fake website", "Malware was found on a shared computer",
    ),
    "billing": (
        "We were charged twice this month", "The invoice amount is wrong",
        "Our payment did not go through", "We need a refund for a cancelled service",
        "Please send a copy of our receipt", "The bill lists a service we never ordered",
        "Our account shows an overdue balance we already paid", "The subscription price went up without notice",
        "We need the invoice addressed to a different department", "A late fee was added in error",
        "Our card payment was declined", "Finance needs a statement of account",
    ),
}

EVERYDAY_IMPACTS = {
    "low": (
        "It can wait until next week.",
        "Just letting you know for the records.",
        "Nothing is broken right now; it is only a small request.",
        "This is not urgent and nobody is blocked.",
    ),
    "medium": (
        "We are managing for now but it is slowing us down.",
        "People can still work, just more slowly.",
        "We found a temporary way around it.",
        "Some staff are affected but most can carry on.",
    ),
    "high": (
        "Nobody can work until this is fixed.",
        "This is urgent and we have no backup option.",
        "Customers are affected right now.",
        "Everything has stopped and we need help immediately.",
    ),
}

TRAINING = tuple(
    (f"{scenario}. {wording[index % len(wording)]}", category, priority)
    for seeds, impacts in ((SCENARIOS, IMPACTS), (EVERYDAY_SCENARIOS, EVERYDAY_IMPACTS))
    for category, scenarios in seeds.items()
    for index, scenario in enumerate(scenarios)
    for priority, wording in impacts.items()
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
