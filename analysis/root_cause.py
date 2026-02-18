def root_cause_analysis(args):
    issue = args.get("issue", "unknown")
    logs = args.get("logs", "")
    environment = args.get("environment", "unknown")

    findings = []
    confidence = "low"                                 

    if not logs:
        return {                                      
            "issue": issue,
            "message": "Logs not provided",
            "next_steps": [
                "Enable debug logs",
                "Capture browser + backend logs"
            ]
        }

    logs_lower = logs.lower()

    if "null" in logs_lower or "nonetype" in logs_lower:
        findings.append("Null handling issue")
        confidence = "high"

    if "404" in logs or "500" in logs:
        findings.append("Backend/API error")
        confidence = "high"

    if "timeout" in logs_lower:
        findings.append("Performance or network issue")
        confidence = "medium"

    if not findings:
        findings.append("State or business logic issue")
        confidence = "medium"

    return {
        "issue": issue,
        "environment": environment,
        "probable_root_causes": findings, 
        "confidence": confidence,           
        "suggested_debug_flow": [           
            "Reproduce same user flow",
            "Trace last success state",
            "Check state mutation"
        ]
    }
