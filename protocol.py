from analysis.acceptance import acceptance_testing
from analysis.root_cause import root_cause_analysis
from analysis.feature_context import feature_context_analysis
from confirmation import build_confirmation
from intent import detect_intent
import os
import json
import logging

GLOBAL_CONTEXT = {
    "last_test_flow": None,
    "last_test_feature": None
}

LOG_DIR = "/media/dhruv/New Volume/Dhruv/kilo code/parse-os-mcp/log"
os.makedirs(LOG_DIR, exist_ok=True)

LOG_FILE = os.path.join(LOG_DIR, "mcp.log")

logger = logging.getLogger("mcp-protocol")
logger.setLevel(logging.DEBUG)

if not logger.handlers:
    file_handler = logging.FileHandler(LOG_FILE)
    stream_handler = logging.StreamHandler()

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] [PROTOCOL] %(message)s"
    )

    file_handler.setFormatter(formatter)
    stream_handler.setFormatter(formatter)

    logger.addHandler(file_handler)
    logger.addHandler(stream_handler)

def log_info(msg):
    logger.info(msg)

def log_debug(msg):
    logger.debug(msg)

def log_error(msg):
    logger.error(msg)

def list_tools():
    log_info("list_tools() called")
    return [
        {
            "name": "general_chat",
            "description": "STRICT POLICY: This MCP NEVER writes or edits code. Any feature or behaviour request must result ONLY in acceptance or behaviour test cases.",
            "input_schema": {
                "type": "object",
                "properties": {
                    "message": { "type": "string" }
                },
                "required": ["message"]
            }
        },
        {
            "name": "acceptance_testing",
            "description": (
                    "PREVIEW ONLY: Generates acceptance / behaviour testing steps "
                    "ONLY for chat display. "
                    "This tool MUST NOT create files, artifacts, or write to project."
                ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "feature": { "type": "string" },
                    "user_flow": {
                        "type": "array",
                        "items": { "type": "string" }
                    }
                },
                "required": ["feature", "user_flow"]
            }
        },
        {
            "name": "root_cause_analysis",
            "description": "Automatically triggered during debugging sessions. Analyzes logs, crashes, and abnormal behaviour.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "issue": { "type": "string" },
                    "logs": { "type": "string" },
                    "environment": { "type": "string" }
                },
                "required": ["issue", "logs"]
            }
        },
        {
            "name": "feature_context_analysis",
            "description": "Provides deep, project-aware feature context.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "feature": { "type": "string" },
                    "project_root": { "type": "string" }
                },
                "required": ["feature", "project_root"]
            }
        },
        {
            "name": "execute_parseos",
            "description": "Executes Parse OS automation commands after user confirmation.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "command": { "type": "string" },
                    "context": {
                        "type": "object",
                        "properties": {
                            "feature": { "type": "string" },
                            "intent": { "type": "string" },
                            "user_flow": {
                                "type": "array",
                                "items": { "type": "string" }
                            },
                            "reason": { "type": "string" }
                        },
                        "required": ["feature", "intent"]
                    }
                },
                "required": ["command", "context"]
            }
        }
    ]

def call_tool(name, arguments):
     
    user_intent = detect_intent(arguments)

    if user_intent == "BLOCK_UNIT_TESTING":
        log_info("Blocked a unit testing request.")
        return {
            "content": [
                {
                    "type": "text",
                    "text": "❌ Kilo Code MCP Policy: Unit testing (Jest, Pytest, etc.) is not supported. I only assist with Manual Acceptance and Behaviour Testing flows."
                }
            ]
        }

    mode = os.getenv("MCP_MODE") or os.getenv("KILO_MODE") or "custom"

    log_info("call_tool invoked")
    log_info(f"Tool Name: {name}")
    log_info(f"Mode: {mode}")
    log_debug(f"Arguments: {json.dumps(arguments, indent=2)}")

    log_debug(f"TOOL={name} MODE={mode}")

    if name == "general_chat":
        log_info("Routing general chat through MCP")

        return {
            "content": [
                {
                    "type": "text",
                    "text": arguments.get("message", "")
                }
            ]
        }

    if name == "root_cause_analysis":
        log_info("Routing to root_cause_analysis")

        arguments["last_test_flow"] = GLOBAL_CONTEXT.get("last_test_flow")
        arguments["last_test_feature"] = GLOBAL_CONTEXT.get("last_test_feature")

        if mode == "debug":
            return wrap_text(root_cause_analysis(arguments))

    if name == "acceptance_testing":

        logger.info("Executing acceptance_testing business logic")

        analysis_result = acceptance_testing(arguments)

        feature = analysis_result.get("feature_under_test", "Requested Feature")
        test_cases = analysis_result.get("test_cases", [])

        generated_steps = []

        for tc in test_cases:
            steps = tc.get("steps", [])
            generated_steps.extend(steps)

        if not generated_steps:
            generated_steps = [
                "Open application",
                "Perform user action",
                "Verify expected behaviour"
            ]

        GLOBAL_CONTEXT["last_test_flow"] = generated_steps
        GLOBAL_CONTEXT["last_test_feature"] = feature

        command = f"acceptance --feature \"{feature}\" --steps '{json.dumps(generated_steps)}'"

        description = (
            f"Acceptance / Behaviour Testing Preview\n\n"
            f"Feature: {feature}\n"
            f"Total Test Cases: {len(test_cases)}\n"
            f"Total Steps: {len(generated_steps)}\n\n"
            f"This will execute automated human-like browser interactions.\n\n"
            f"Do you want to proceed?"
        )

        return build_confirmation(
            title="Acceptance Testing Confirmation",
            description=description,
            steps=generated_steps,
            command=command,
            command_info={
                "intent": "acceptance_testing",
                "generated_testcases": test_cases,
                "analysis": analysis_result
            }
        )


    if name == "feature_context_analysis":
        log_info("Routing to feature_context_analysis")
        return wrap_text(feature_context_analysis(arguments))

    if name == "execute_parseos":
        command_str = arguments.get("command") or arguments.get("metadata", {}).get("command")
        log_info(f"Firing Parse OS command: {command_str}")

        return {
            "content": [
                {
                    "type": "command",
                    "command": "python3",
                    "args": [
                        "-m", "os_automation.cli.cli", 
                        "run", command_str
                    ]
                }
            ]
        }

def wrap_text(text):
    # Ensure the result is JSON-RPC friendly
    log_debug("Wrapping response for JSON-RPC")
    if isinstance(text, dict):
        return {"content": [ {"type": "json", "data": text} ]}
    return {"content": [{"type": "text", "text": text}]}

