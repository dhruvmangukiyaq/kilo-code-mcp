# MCP Custom Mode – Kilo Code Integration

## Overview
This project implements a **custom MCP (Model Context Protocol) server** integrated with **Kilo Code** to enable **manual, acceptance, and behaviour testing automation** with a **user‑confirmed execution flow**.

The core idea is:
- MCP server should work **even if only MCP is installed** (no custom mode installed).
- Any **testing‑related prompt (except unit testing)** must reach our MCP server.
- Before executing **any automation (ParseOS / OS / Browser)**, the **user must explicitly confirm** inside the Kilo Code UI.
- Custom mode enhances the experience but is **not mandatory** for core functionality.

---

## Key Objectives

- ✅ Support **Manual / Acceptance / Behaviour testing** only
- ❌ Explicitly block **Unit testing** (pytest, jest, junit, etc.)
- ✅ Intent‑based routing (testing / debug / feature)
- ✅ User confirmation before execution
- ✅ Project‑aware test case generation
- ✅ Works with **built‑in Kilo Code modes** (Debug, Orchestrator, etc.)

---

## High‑Level Architecture

```
Kilo Code UI
   │
   │ (User Prompt)
   ▼
MCP Client
   │
   │ JSON‑RPC
   ▼
MCP Server (server.py)
   │
   ├─ intent.py            → Detect intent (testing / debug / feature)
   ├─ protocol.py          → Tool routing & confirmation logic
   ├─ acceptance.py        → Acceptance test case generation
   ├─ feature_context.py   → Project‑aware feature analysis
   ├─ root_cause.py        → Debug & RCA analysis
   └─ confirmation.py      → Yes / No execution UI
```

---

## MCP Configuration

### `mcp.json`

```json
{
  "mcpServers": {
    "demo-mcp": {
      "command": "/usr/bin/python3",
      "args": ["/media/hr/newDisk/Dhruv/kilo_code/main_project/server.py"],
      "disabled": false,
      "alwaysAllow": [
        "acceptance_testing",
        "execute_parseos",
        "root_cause_analysis",
        "feature_context_analysis"
      ]
    }
  }
}
```

This ensures:
- MCP server is always reachable
- Required tools are auto‑approved

---

## Supported Capabilities

### From `initialize` Response

```json
"testing": {
  "manual": true,
  "acceptance": true,
  "behavior": true,
  "unit": false
}
```

### Key Rules
- Manual / Acceptance / Behaviour → ✅ Allowed
- Unit Testing → ❌ Blocked

---

## Intent Detection Logic

### Intent Categories

| Intent Type | Description |
|------------|------------|
| testing | Manual / acceptance / behaviour testing |
| debug | Errors, failures, crashes, timeouts |
| feature | New features or enhancements |
| unit_test | Pytest, Jest, JUnit, mocks (BLOCKED) |

### Blocking Unit Testing
If unit testing keywords are detected:

- Request is rejected
- User receives a policy message

---

## Tooling Overview

### 1. `acceptance_testing`
**Purpose**
- Generate manual / behavioural acceptance test cases

**Triggered When**
- User asks to test, validate, verify, acceptance, behaviour, flow

**Output**
- Test cases
- Confirmation UI (preview)

---

### 2. Confirmation Experience (CRITICAL)

Before **any execution**:
- User sees:
  - Feature name
  - Test steps (numbered)
  - Total test cases
  - Clear description of what will run

User Actions:
- ✅ Yes → Execute automation
- ❌ No → Cancel safely

This applies to **ANY execution**, not only commands.

---

### 3. `execute_parseos`

**Runs only after confirmation**

Executes:
- OS automation
- Browser automation
- Human‑like automation

---

### 4. `feature_context_analysis`

**Purpose**
- Understand project structure
- Map UI / Service / API layers
- Help generate better acceptance tests

---

### 5. `root_cause_analysis`

**Purpose**
- Analyze errors, logs, failures
- Suggest probable root causes
- Guide debugging flow

---

## Question‑wise Requirement Mapping

### Question 1 – MCP Installed Only

✅ Even if:
- Only MCP server is installed
- User uses built‑in Kilo Code modes (Debug / Orchestrator / Code)

If user prompt contains:
- Acceptance / behaviour / manual testing

➡ MCP server **must be called**
➡ Logs must be generated
➡ Test cases must be produced

❌ Unit testing requests are ignored

---

### Question 2 – Custom Mode Experience

When **Custom Mode is selected**:

- Enhanced confirmation UI
- Clear description of:
  - What will be tested
  - How many test cases
  - What automation will run

This ensures:
- Safe execution
- Predictable user experience

---

## Testing Guidelines (For Developers)

### What to Test

- MCP server receives calls without custom mode
- Testing prompts reach MCP from all Kilo Code modes
- Unit testing prompts are blocked
- Confirmation UI always appears before execution
- Execution happens **only after Yes**

### What NOT to Test

- Unit test code generation
- Framework‑specific test code (pytest, jest)

---

## Logging

Logs are written to:

- `mcp_server.log`
- `log/mcp.log`

Used for:
- Debugging
- Validation during development
- Ensuring correct routing

---

## Summary

This project ensures:

- MCP‑first testing architecture
- Strong safety via confirmation
- Clear separation of concerns
- Custom mode = enhanced UX, not dependency

**Prime focus:**
> Acceptance & Behaviour testing with user trust and control

---

## Version

- MCP Protocol: `2024-11-05`
- Server Version: `1.0.0`

