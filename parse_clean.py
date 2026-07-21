import json


def parse_findings(json_path):
    # Open the JSON file and load its contents
    with open(json_path, encoding="utf-8") as f:#UTF-8 encoding is used to ensure that the file is read correctly, especially if it contains non-ASCII characters. This is important for maintaining data integrity and avoiding errors during parsing.
        data = json.load(f)

    findings = []
    # Iterate over each result in the "results" list of the JSON data
    for r in data.get("results", []):
        # Extract the "extra" and "metadata" dictionaries from the current result
        extra = r.get("extra", {})
        meta = extra.get("metadata", {})
        # Append a dictionary containing relevant information about the finding to the findings list
        findings.append({
            "rule_id": r.get("check_id"),
            "file": r.get("path"),
            "start_line": r.get("start", {}).get("line"),
            "start_col": r.get("start", {}).get("col"),
            "end_line": r.get("end", {}).get("line"),
            "end_col": r.get("end", {}).get("col"),
            # severity, lines (snippet), is_ignored all live inside "extra"
            # in Opengrep's actual output -- confirmed against sanity_check.json
            "severity": extra.get("severity", "UNKNOWN"),
            "message": extra.get("message", ""),
            "snippet": extra.get("lines", "").strip(),
            "is_ignored": extra.get("is_ignored", False),
            "cwe": meta.get("cwe", []),
            "owasp": meta.get("owasp", []),
            "likelihood": meta.get("likelihood"),
            "impact": meta.get("impact"),
            "confidence": meta.get("confidence"),
        })
    return findings


def print_findings(findings):
    for f in findings:
        print("-" * 60)
        for k, v in f.items():
            # Print each key-value pair in the finding dictionary, formatting the key to be left-aligned with a width of 15 characters for better readability
            print(f"{k:15}: {v}")


if __name__ == "__main__":
    results = parse_findings("sanity_check.json")
    print_findings(results)
