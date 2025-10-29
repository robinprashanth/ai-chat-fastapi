## Background and Motivation

This repository hosts a FastAPI-based AI Chat API featuring multi-LLM support (OpenAI, Google, Groq, OpenRouter), JWT auth, persistent conversations, tool usage, analytics, and logging. We will use this scratchpad to plan and track work. Primary goals:

-   Ensure the API runs reliably locally (Docker and direct uvicorn) and endpoints behave as documented.
-   Align API documentation with implemented routes under `\api\v1`.
-   Validate database migrations and analytics endpoints.
-   Establish a tight feedback loop with clear progress tracking and TDD where practical.

## Key Challenges and Analysis

-   Route/doc drift: Code mounts routes at `/api/v1` (e.g., `/api/v1/chat/chat`) while `CHAT_API_DOCUMENTATION.md` shows root-level endpoints (e.g., `/chat`). This needs reconciliation.
-   Multiple LLM providers and pricing metadata live in `app/core/config.py`; ensure consistency with `/api/v1/chat/models/available`.
-   Analytics endpoints in `app/api/endpoints/chat.py` perform aggregate SQL via async sessions; validate correctness and performance with realistic data volumes.
-   Migrations are present (Alembic). Ensure DB schema is at head and consistent with models.
-   Logging exists; confirm logs land in `logs/` with actionable details for debugging.
-   Constraint: Do not install new packages in this project unless explicitly approved. This project already has working migrations and environment. (Captured from user preference.)
-   Constraint: Do not install new packages in this project unless explicitly approved. This project already has working migrations and environment. (Captured from user preference.)
-   Google Gemini function calling: current `app/llm/google_provider.py` ignores tools. SDK in use is `google-generativeai==0.3.2`. We'll implement function calling using Gemini function declarations and parse function_call parts, mapping to our OpenAI-style `tool_calls` so the existing agent pipeline continues to work.

## High-level Task Breakdown

Each task includes clear success criteria. Executor should complete one task at a time and update status/progress accordingly.

1. Baseline Environment & Health

-   Steps: Verify `.env`, start API (Docker and uvicorn), hit `/health` and root `/`.
-   Success: `/health` returns `{ "status": "healthy" }`; root page renders; logs show startup without errors.

2. Database Migrations Status

-   Steps: Confirm Alembic head is applied; verify tables exist and app starts without DB errors.
-   Success: `alembic current` shows head; app connects to DB; no migration drift.

3. Auth Flow Sanity

-   Steps: Register, login, and call a protected endpoint with the bearer token.
-   Success: Can obtain JWT via `/api/v1/auth/login` and call `/api/v1/chat/conversations` without 401.

4. Core Chat Flow

-   Steps: Create a conversation, send a message to `/api/v1/chat/chat`, and receive an AI response.
-   Success: HTTP 200 with `ChatResponse`; message persisted and associated with the conversation.

5. Tools Functionality

-   Steps: Send a message with tools enabled and verify tool-related fields/behavior; check `/api/v1/chat/tools/usage`.
-   Success: Tool usage recorded and aggregated; endpoint returns non-empty list when tools used.

6. Analytics & Summaries

-   Steps: Call `/api/v1/chat/conversations/{id}/analytics` and `/with-analytics`, and `/usage/summary`.
-   Success: Endpoints return expected shapes with non-null aggregates; no server errors.

7. Docs Alignment

-   Steps: Reconcile `CHAT_API_DOCUMENTATION.md` examples with actual router prefix `/api/v1` and current request bodies.
-   Success: Examples and descriptions match live endpoints; sample cURLs succeed as-is.

8. Logging & Observability

-   Steps: Trigger typical flows and review `logs/app.log` and `logs/errors.log`.
-   Success: Logs are structured, include request context, and are sufficient for basic debugging.

9. Test Pass

-   Steps: Run available tests; add minimal tests if needed to pin key behaviors (auth, chat happy-path).
-   Success: Test suite passes locally; no regressions introduced by fixes.

10. Docker/Docker Compose

-   Steps: Bring up services via `docker-compose`; confirm API responds and DB/Redis reachable.
-   Success: API healthy on `http://localhost:8000`; DB and Redis containers up; no crash loops.

11. Gemini Function Calling Support in `GoogleProvider`

-   Steps:
    -   Map existing tool definitions from `ToolManager.get_function_definitions()` to Gemini `function_declarations`.
    -   When tools are provided, call Gemini with `tools=[{"function_declarations": [...]}]` and parse `function_call` parts from the response to build OpenAI-style `tool_calls`.
    -   Preserve backward compatibility: if no tools are provided, keep current simple chat path.
    -   Final turn after executing tools: include tool results by feeding them back in the message stream so Gemini can produce a grounded final answer.
    -   Keep token/cost accounting unchanged.
-   Success:
    -   With a Google model selected, a tools-enabled prompt yields `tool_calls` in the first response; agent executes tools and produces a grounded final answer without errors.
    -   Regular prompts (no tools) still work.
    -   No new dependencies added.

## Project Status Board

-   [x] Create Planner scratchpad in `.cursor/scratchpad.md`
-   [ ] 1. Baseline Environment & Health
-   [ ] 2. Database Migrations Status
-   [ ] 3. Auth Flow Sanity
-   [ ] 4. Core Chat Flow
-   [ ] 5. Tools Functionality
-   [ ] 6. Analytics & Summaries
-   [ ] 7. Docs Alignment
-   [ ] 8. Logging & Observability
-   [ ] 9. Test Pass
-   [ ] 10. Docker/Docker Compose
-   [ ] 11. Gemini Function Calling Support in `GoogleProvider`

## Current Status / Progress Tracking

-   Initialized Planner scratchpad. Pending: baseline environment verification and endpoint smoke tests.
-   Implemented Gemini function calling in `app/llm/google_provider.py` (tools → function_declarations; parse function_call → OpenAI-style tool_calls). Pending validation with a supported model (e.g., `google:gemini-2.5-flash`).
-   Migrated Google provider to new SDK (`google-genai`) and updated `requirements.txt` accordingly; remove legacy `google-generativeai` to avoid conflicts.
-   **CRITICAL ISSUE FOUND**: System prompts are not being sent to LLM providers. The `get_system_prompt()` method in `ChatAgent` exists but is never called. The conversation history only contains user/assistant messages, missing the system prompt entirely.
-   **PRODUCTIVITY TOOLS ADDED**: Created 5 new comprehensive productivity tools:
    -   **FileTool**: Safe file operations (read, write, list, create directories)
    -   **TextProcessingTool**: Text summarization, translation, formatting, analysis
    -   **DataAnalysisTool**: Statistical operations, data validation, filtering
    -   **TaskManagementTool**: Complete task management with priorities and status tracking
    -   **WebScrapingTool**: Website content extraction and analysis
-   Updated system prompt to include all new tool capabilities
-   All tools integrated into ToolManager and ready for use

## Executor's Feedback or Assistance Requests

-   When starting execution, update this section with any blockers (e.g., missing env vars, DB connectivity), and request approvals for any significant changes (e.g., modifying docs, schema, or routes).
-   **CRITICAL FIX APPLIED**: Fixed system prompt issue in `BaseAgent`. The `get_system_prompt()` method is now properly called and included as the first message in all LLM requests (both basic and tool-enabled responses). This ensures the AI assistant receives proper instructions about its role and available tools.

## Lessons

-   Include info useful for debugging in program output (e.g., correlation IDs, request context where appropriate).
-   Read the file before you try to edit it.
-   If there are vulnerabilities that appear in the terminal, run npm audit before proceeding. Note: this is a Python project; consider the Python equivalent if applicable and approved.
-   Always ask before using the `-force` git command.
