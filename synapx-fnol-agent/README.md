# FNOL Processing Agent

- Description
  This project processes FNOL (First Notice of Loss) documents.
  It extracts basic claim information, checks for missing mandatory fields, and decides how the claim should be routed.

- Features
  Reads FNOL documents from a file
  Supports .txt and text-based .pdf files
  Extracts key claim details
  Identifies missing information
  Routes claims using simple rules

- Input
  FNOL document in .txt or .pdf format.
  Document should contain standard FNOL labels such as:
  Policy Number
  Date of Loss
  Description
  Estimated Damage
  Routing Rules

Missing required fields → Manual Review
Fraud-related keywords → Investigation
Injury claims → Specialist Queue
Estimated damage below 25,000 → Fast-track.

## Steps to Run

python main.py sample_fnol.txt

## Output

The program prints a JSON response containing:
Extracted fields
Missing fields
Recommended route
Reason for routing.
