"""Command-line tool.

  python run_incident.py                          # interactive (type SAMPLE for the demo)
  python run_incident.py --file data/incidents/INC-01.json
  python run_incident.py --file data/incidents/INC-01.json --out report.md
"""
import argparse
import getpass
import json
import os

from incident_analyzer import analyze_incident, render_markdown

SAMPLE_FILE = os.path.join(os.path.dirname(__file__), "data", "incidents", "INC-01.json")


def get_api_key() -> str:
    key = os.environ.get("GEMINI_API_KEY", "").strip() or getpass.getpass("Enter your Gemini API key: ").strip()
    if not key:
        raise SystemExit("No API key provided.")
    return key


def ask(prompt: str) -> str:
    return input(prompt).strip() or "Not provided"


def collect_incident() -> dict:
    print("\n=== Enter the incident details ===")
    print("Tip: type SAMPLE for the demo incident, or leave a field empty to skip it.\n")
    machine_id = input("Machine ID (e.g. CNC-04): ").strip()
    if machine_id.upper() == "SAMPLE":
        with open(SAMPLE_FILE, encoding="utf-8") as f:
            return json.load(f)
    return {
        "machine_id": machine_id or "Unknown",
        "operator_report": ask("Operator report (what the operator saw/did): "),
        "machine_log": ask("Machine log (alarms/errors with timestamps): "),
        "maintenance_history": ask("Maintenance history (recent repairs/parts): "),
        "production_report": ask("Production report (output loss/downtime): "),
    }


def main():
    parser = argparse.ArgumentParser(description="AI Production Incident Analyzer")
    parser.add_argument("--file", help="incident JSON file")
    parser.add_argument("--out", help="save the Markdown report here")
    args = parser.parse_args()

    api_key = get_api_key()
    if args.file:
        with open(args.file, encoding="utf-8") as f:
            incident = json.load(f)
    else:
        incident = collect_incident()

    print("\nAnalyzing... (can take up to a minute)\n")
    md = render_markdown(analyze_incident(incident, api_key))
    print("\n" + md)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            f.write(md)
        print(f"\nSaved to {args.out}")


if __name__ == "__main__":
    main()
