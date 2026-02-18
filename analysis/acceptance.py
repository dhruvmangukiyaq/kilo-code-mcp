import json

def acceptance_testing(args):
    """
    Generates Manual Acceptance / Behaviour Testing steps
    and prepares Parse OS executable command.
    """

    feature = args.get("feature", "requested module")

    # -----------------------------
    # Define Test Cases
    # -----------------------------
    test_cases = [
        {
            "id": "TC_01",
            "title": f"Verify {feature} navigation",
            "steps": [
                "Open application",
                f"Navigate to {feature} page",
                "Verify all UI elements are visible"
            ],
            "expected": "User should see all controls clearly."
        },
        {
            "id": "TC_02",
            "title": f"Happy path flow for {feature}",
            "steps": [
                "Enter valid input data",
                "Click submit button",
                "Wait for success confirmation"
            ],
            "expected": "Data should be saved and confirmation displayed."
        }
    ]

    # -----------------------------
    # Collect All Steps (Flatten)
    # -----------------------------
    generated_steps = []

    for tc in test_cases:
        steps = tc.get("steps", [])
        generated_steps.extend(steps)

    # Safety fallback
    if not generated_steps:
        generated_steps = [
            "Open application",
            "Perform user action",
            "Verify expected behaviour"
        ]

    # -----------------------------
    # Build Parse OS Command
    # -----------------------------
    # This will be fired via execute_parseos tool
    command = (
        f"acceptance "
        f"--feature \"{feature}\" "
        f"--steps '{json.dumps(generated_steps)}'"
    )

    # -----------------------------
    # Return Structured Response
    # -----------------------------
    return {
        "testing_type": "Manual Acceptance Testing",
        "feature_under_test": feature,
        "test_cases": test_cases,
        "generated_steps": generated_steps,
        "generated_command": command,
        "total_test_cases": len(test_cases),
        "total_steps": len(generated_steps),
        "note": "Only manual/behavioral steps provided as per policy."
    }
