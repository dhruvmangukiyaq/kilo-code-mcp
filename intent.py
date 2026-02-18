def detect_intent(arguments) -> dict:

    message = str(arguments).lower()

    if "unit test" in message or "pytest" in message or "jest" in message:
        return "BLOCK_UNIT_TESTING"

    if any(word in message for word in [
            "test", "testing", "validate", "verify", 
            "check behaviour", "acceptance", "manual test"
    ]):
            return "ACCEPTANCE_TESTING"


    if isinstance(arguments, dict):
        text = " ".join([str(v) for v in arguments.values()]).lower()
    else:
        text = str(arguments).lower()

    intent = {
        "unit_test": False,
        "testing": False,
        "debug": False,
        "feature": False,
    }

    # Block unit tests
    UNIT_TEST_KEYWORDS = ["unit test", "jest", "pytest", "junit"]
    if any(k in text for k in UNIT_TEST_KEYWORDS):
        intent["unit_test"] = True
        return intent

    TESTING_KEYWORDS = [
        "test",
        "testing",
        "acceptance",
        "behavior",
        "behaviour",
        "manually verify",
        "manual verify",
        "verify manually",
        "validate",
        "check functionality",
        "regression",
    ]

    if any(k in text for k in TESTING_KEYWORDS):
        intent["testing"] = True

    # Debug detection
    if any(k in text for k in ["error", "issue", "failed", "debug"]):
        intent["debug"] = True

    # Feature detection
    if any(k in text for k in ["add", "implement", "create", "refactor", "update"]):
        intent["feature"] = True

    return intent
