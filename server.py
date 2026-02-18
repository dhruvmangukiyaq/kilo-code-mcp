import sys
import json
import logging
import traceback
from intent import detect_intent
from protocol import list_tools, call_tool

logging.getLogger("mcp-protocol").info("SERVER CONNECTED VIA KILO MCP")

LOG_FILE = "/media/dhruv/New Volume/Dhruv/kilo code/parse-os-mcp/mcp_server.log"

logger = logging.getLogger("MCP")
logger.setLevel(logging.INFO)

formatter = logging.Formatter(
    "%(asctime)s [%(levelname)s] [MCP] %(message)s"
)

file_handler = logging.FileHandler(LOG_FILE)
file_handler.setFormatter(formatter)

stream_handler = logging.StreamHandler(sys.stderr)
stream_handler.setFormatter(formatter)

logger.addHandler(file_handler)
logger.addHandler(stream_handler)

logger.info("MCP Server booting...")

def send(obj):
    if obj.get("id") is None:
        obj.pop("id", None)

    data = json.dumps(obj)
    sys.stdout.write(data + "\n")
    sys.stdout.flush()
    logger.info("SEND → " + data)


def safe_json_load(line):
    try:
        return json.loads(line)
    except json.JSONDecodeError:
        logger.warning("INVALID JSON → " + line.strip())
        return None

def handle_initialize(req):
    return {
        "jsonrpc": "2.0",
        "id": req.get("id"),
        "result": {
            "protocolVersion": "2024-11-05",
            "capabilities": {

                "tools": {
                        "list": True,
                        "call": True
                },

                "intentRouting": {
                    "testing": True,
                    "acceptance": True,
                    "behavior": True,
                    "debug": True
                },

                "defaultRouting": {
                    "onTestingPrompt": "acceptance_testing",
                    "onDebugPrompt": "root_cause_analysis"
                },

                "automation": {
                    "browser": True,
                    "os": True,
                    "humanLike": True
                },

                "testing": {
                    "manual": True,
                    "acceptance": True,
                    "behavior": True,
                    "unit": False,
                    "performance": False
                },

                "control": {
                    "intentBasedExecution": True,
                    "toolApprovalRequired": True,
                    "dryRunSupported": True
                },

                "execution": {
                    "readOnlyAllowed": True,
                    "writeAllowed": True,
                    "systemCommandAllowed": True
                }
                
            },
            "serverInfo": {
                "name": "demo-mcp",
                "version": "1.0.0"
            }
        }
    }


def handle_tools_list(req):
    return {
        "jsonrpc": "2.0",
        "id": req.get("id"),
        "result": {
            "tools": list_tools()
        }
    }


def handle_tools_call(req):
    params = req.get("params", {})
    tool_name = params.get("name", "")
    args = params.get("arguments", {}) or {}
    confirmed = params.get("confirmed", False)

    logger.info(f"TOOLS/CALL → tool={tool_name}, confirmed={confirmed}")
    logger.debug(f"Arguments → {json.dumps(args, indent=2)}")

    intent = detect_intent(args)
    logger.info(f"Intent detected → {intent}")

    # Handle string responses from detect_intent (BACKWARD COMPATIBILITY)
    if isinstance(intent, str):
        intent = {
            "unit_test": intent == "BLOCK_UNIT_TESTING",
            "testing": intent == "ACCEPTANCE_TESTING",
            "debug": False,
            "feature": False,
        }

    if intent.get("unit_test"):
        logger.info("Unit testing request blocked")
        return {
            "jsonrpc": "2.0",
            "id": req.get("id"),
            "error": {
                "code": -32001,
                "message": (
                    "Unit testing is not supported.\n"
                    "Only Manual / Acceptance / Behaviour testing is allowed."
                )
            }
        }

    if intent.get("testing") and not confirmed:
        logger.info("Testing intent detected → forwarding FULL arguments to protocol")

        # DO NOT sanitize / override
        return call_tool("acceptance_testing", args)
    
    if intent.get("testing") and confirmed:
        logger.info("User confirmed testing → executing ParseOS command with FULL context")

        # First generate the command from acceptance_testing
        test_result = call_tool("acceptance_testing", args)

        # Extract command from the confirmation response
        command = None
        if test_result.get("content"):
            for item in test_result["content"]:
                if item.get("type") == "confirmation":
                    command = item.get("command")
                    break

        return call_tool(
            "execute_parseos",
            {
                **args,  # keep everything user sent
                "command": command,
                "context": {
                    "feature": args.get("feature"),
                    "intent": "acceptance_testing",
                    "user_flow": args.get("user_flow"),
                    "reason": "User approved automation execution"
                }
            }
        )

    if intent.get("debug"):
        logger.info("Debug intent detected → generating acceptance test flow")

        return call_tool(
            "acceptance_testing",
            {
                "feature": args.get("feature") or "Debug scenario",
                "user_flow": args.get("user_flow") or [
                    "Trigger issue",
                    "Observe incorrect behaviour",
                    "Verify system stability"
                ],
                "command": args.get("command") or
                           "open browser and reproduce issue"
            }
        )

    if intent.get("feature"):
        logger.info("Routing → feature_context_analysis")
        return call_tool("feature_context_analysis", args)

    logger.info("Fallback → general_chat")
    return call_tool(
        "general_chat",
        {
            "message": (
                "Custom Mode Active.\n\n"
                "I am ready to assist with:\n"
                "- Acceptance / Behaviour testing\n"
                "- Debug investigation\n"
                "- Feature analysis\n\n"
                "Describe what you would like to do."
            )
        }
    )


logger.info("MCP Server started")

for line in sys.stdin:
    try:
        line = line.strip()

        if not line:
            logger.warning("STDIN closed, shutting down")
            continue

        line = line.strip()

        if not line.startswith("{"):
            logger.warning("Non JSON input ignored → " + line)
            continue

        logger.info("RECV → " + line)

        req = safe_json_load(line)
        if not req:
            continue

        method = req.get("method")

        if method == "initialize":
            send(handle_initialize(req))

        elif method == "tools/list":
            send(handle_tools_list(req))

        elif method == "notifications/initialized":
            # Standard MCP notification - acknowledge and continue
            logger.info("MCP handshake complete - notifications/initialized received")
            continue

        elif method == "tools/call":
            send(handle_tools_call(req))

        else:
            send({
                "jsonrpc": "2.0",
                "id": req.get("id"),
                "error": {
                    "code": -32601,
                    "message": f"Unknown method: {method}"
                }
            })

    except KeyboardInterrupt:
        logger.info("Server stopped by user")
        break

    except Exception:
        logger.error("Fatal error in main loop")
        logger.error(traceback.format_exc())

logger.info("MCP Server shutdown complete")
