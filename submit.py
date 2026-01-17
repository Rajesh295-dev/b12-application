import json
import hmac
import hashlib
import datetime
import os
import sys
import requests

SIGNING_SECRET = b"hello-there-from-b12"
SUBMISSION_URL = "https://b12.io/apply/submission"

def iso_timestamp():
    return datetime.datetime.utcnow().isoformat(timespec="milliseconds") + "Z"

def main():
    payload = {
        "action_run_link": os.environ["ACTION_RUN_LINK"],
        "email": os.environ["EMAIL"],
        "name": os.environ["NAME"],
        "repository_link": os.environ["REPOSITORY_LINK"],
        "resume_link": os.environ["RESUME_LINK"],
        "timestamp": iso_timestamp(),
    }

    # Canonical JSON: sorted keys, compact separators, UTF-8
    body = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode("utf-8")

    signature = hmac.new(
        SIGNING_SECRET,
        body,
        hashlib.sha256
    ).hexdigest()

    headers = {
        "Content-Type": "application/json",
        "X-Signature-256": f"sha256={signature}",
    }

    response = requests.post(SUBMISSION_URL, data=body, headers=headers)

    if response.status_code != 200:
        print("Submission failed:", response.status_code, response.text)
        sys.exit(1)

    data = response.json()
    print("Receipt:", data["receipt"])

if __name__ == "__main__":
    main()
