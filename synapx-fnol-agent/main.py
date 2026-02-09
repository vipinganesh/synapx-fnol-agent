import json
import sys
import re

FRAUD_KEYWORDS = ["fraud", "inconsistent", "staged"]


def extract_fields_from_lines(lines):
    data = {}

    for line in lines:
        if ":" in line:
            key, value = line.split(":", 1)
            value = value.strip()
            data[key.strip().lower()] = value if value else None

    return data


def process_fnol(text):
    lines = text.splitlines()
    parsed = extract_fields_from_lines(lines)

    extracted = {
        "policyInformation": {
            "policyNumber": parsed.get("policy number"),
            "policyholderName": parsed.get("policyholder name"),
            "effectiveDates": parsed.get("effective dates")
        },
        "incidentInformation": {
            "date": parsed.get("date of loss"),
            "time": parsed.get("time of loss"),
            "location": parsed.get("location"),
            "description": parsed.get("description")
        },
        "involvedParties": {
            "claimant": None,
            "thirdParties": [],
            "contactDetails": None
        },
        "assetDetails": {
            "assetType": "Automobile",
            "assetId": parsed.get("vin"),
            "estimatedDamage": parsed.get("estimated damage")
        },
        "claimDetails": {
            "claimType": parsed.get("claim type"),
            "attachments": parsed.get("attachments"),
            "initialEstimate": parsed.get("initial estimate")
        }
    }

    # -------- Missing Fields --------
    missing_fields = []

    if not extracted["policyInformation"]["policyNumber"]:
        missing_fields.append("Policy Number")

    if not extracted["policyInformation"]["policyholderName"]:
        missing_fields.append("Policyholder Name")

    if not extracted["incidentInformation"]["date"]:
        missing_fields.append("Date of Loss")

    if not extracted["incidentInformation"]["description"]:
        missing_fields.append("Incident Description")

    if not extracted["assetDetails"]["estimatedDamage"]:
        missing_fields.append("Estimated Damage")

    if not extracted["claimDetails"]["initialEstimate"]:
        missing_fields.append("Initial Estimate")

    description = extracted["incidentInformation"]["description"] or ""

    # -------- Routing Logic --------
    if missing_fields:
        route = "Manual Review"
        reason = "Mandatory claim fields are missing."

    elif any(word in description.lower() for word in FRAUD_KEYWORDS):
        route = "Investigation Flag"
        reason = "Fraud indicators found in description."

    elif extracted["claimDetails"]["claimType"] and \
            extracted["claimDetails"]["claimType"].lower() == "injury":
        route = "Specialist Queue"
        reason = "Claim involves injury."

    elif extracted["assetDetails"]["estimatedDamage"]:
        try:
            amount = int(re.sub(r"[^\d]", "", extracted["assetDetails"]["estimatedDamage"]))
            if amount < 25000:
                route = "Fast-track"
                reason = "Estimated damage below threshold."
            else:
                route = "Standard Processing"
                reason = "Estimated damage above threshold."
        except:
            route = "Manual Review"
            reason = "Unable to parse damage amount."

    else:
        route = "Manual Review"
        reason = "Insufficient data."

    return {
        "extractedFields": extracted,
        "missingFields": missing_fields,
        "recommendedRoute": route,
        "reasoning": reason
    }


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py sample_fnol.txt")
        return

    with open(sys.argv[1], "r", encoding="utf-8") as f:
        text = f.read()

    result = process_fnol(text)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
