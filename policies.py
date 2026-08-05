"""
policies.py
One fake policy rule, since we only have one fraud type now (upcoding).
"""

POLICY = {
    "policy_id": "PP-104",
    "title": "Office visit complexity coding",
    "text": "Providers must bill the code matching the actual visit complexity. "
             "Heavy use of the highest-complexity code, well above peer average, "
             "should be reviewed for possible upcoding.",
}