"""
Backboard 4-agent startup pipeline: Idea Analyzer → Market Researcher → Risk Analyst → Strategy Planner.
Run with: python orchestrator.py
Requires BACKBOARD_API_KEY in .env or environment.
"""
import asyncio
import json
import os
import websockets
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

# Override with USAGE_WS_URL in .env for different host/port (e.g. ws://other:8765)
UI_WS_URL = os.environ.get("USAGE_WS_URL", "ws://localhost:8765")
AGENTS = [
    ("Idea Analyzer", "Analyze the startup idea for clarity and viability."),
    ("Market Researcher", "Research the market and competition."),
    ("Risk Analyst", "Identify risks and mitigation strategies."),
    ("Strategy Planner", "Produce the final strategy and recommendations."),
]


def get_api_key() -> str:
    key = os.environ.get("BACKBOARD_API_KEY")
    if not key or not key.strip():
        raise RuntimeError(
            "BACKBOARD_API_KEY environment variable is not set. "
            "Example (PowerShell): $env:BACKBOARD_API_KEY=\"YOUR_API_KEY\" "
            "Or add it to a .env file in this directory."
        )
    return key.strip()


from backboard_usage.cost import estimate_cost as _estimate_cost


async def send_usage(ws, payload: dict) -> None:
    if ws is None:
        return
    try:
        await ws.send(json.dumps(payload))
    except Exception:
        pass


async def run_startup_pipeline(idea: str) -> None:
    api_key = get_api_key()

    try:
        from backboard import BackboardClient
    except ImportError:
        raise RuntimeError(
            "Backboard SDK not installed. Run: pip install backboard-sdk"
        ) from None

    by_agent: dict = {}
    by_model: dict = {}
    total_tokens = 0
    total_cost = 0.0

    async with BackboardClient(api_key=api_key) as client:
        try:
            assistant = await client.create_assistant(
                name="Startup Pipeline",
                system_prompt="You are a startup strategy expert. Respond concisely.",
            )
        except TypeError:
            try:
                assistant = await client.create_assistant(
                    name="Startup Pipeline",
                    instructions="You are a startup strategy expert. Respond concisely.",
                )
            except TypeError:
                assistant = await client.create_assistant(name="Startup Pipeline")
        thread = await client.create_thread(assistant.assistant_id)

        content_so_far = idea
        ws = None
        try:
            ws = await websockets.connect(UI_WS_URL)
        except Exception:
            print("\n*** No live usage in UI: usage server is not running. ***")
            print("  To see live tokens & cost in the browser:")
            print("  1. In another terminal run:  python usage_server.py")
            print("  2. Open http://localhost:8766")
            print("  3. Then run this script again.\n")

        try:
            for agent_name, step_prompt in AGENTS:
                user_content = (
                    f"{step_prompt}\n\nCurrent context:\n{content_so_far}"
                    if content_so_far else step_prompt
                )
                response = await client.add_message(
                    thread_id=thread.thread_id,
                    content=user_content,
                    stream=False,
                )
                text = getattr(response, "content", None) or getattr(
                    response, "latest_message", None
                )
                if hasattr(text, "content"):
                    text = text.content
                content_so_far = (content_so_far + "\n\n---\n\n" + (text or ""))[:8000]

                # Backboard SDK MessageResponse has input_tokens, output_tokens, total_tokens, model_name, model_provider (no "cost" field)
                inp = getattr(response, "input_tokens", None) or 0
                out = getattr(response, "output_tokens", None) or 0
                tok = getattr(response, "total_tokens", None) or (inp + out) or 0
                model_name_val = getattr(response, "model_name", None) or getattr(response, "model", None)
                model_provider_val = getattr(response, "model_provider", None)
                if model_provider_val and model_name_val:
                    model = f"{model_provider_val}/{model_name_val}"
                else:
                    model = model_name_val or model_provider_val
                cost = getattr(response, "cost", None)
                if cost is None or cost == 0:
                    cost = _estimate_cost(model, inp, out)
                if tok or cost:
                    total_tokens += tok
                    total_cost += cost
                    by_agent[agent_name] = by_agent.get(agent_name, {"tokens": 0, "cost": 0.0})
                    by_agent[agent_name]["tokens"] += tok
                    by_agent[agent_name]["cost"] += cost
                    if model:
                        by_model[model] = by_model.get(model, {"tokens": 0, "cost": 0.0})
                        by_model[model]["tokens"] += tok
                        by_model[model]["cost"] += cost
                else:
                    by_agent[agent_name] = by_agent.get(agent_name, {"tokens": 0, "cost": 0.0})
                    if model:
                        by_model[model] = by_model.get(model, {"tokens": 0, "cost": 0.0})

                if ws:
                    await send_usage(ws, {
                        "event": "usage",
                        "agent": agent_name,
                        "total_tokens": total_tokens,
                        "total_cost": total_cost,
                        "by_agent": by_agent,
                        "by_model": by_model,
                    })

            if ws:
                await send_usage(ws, {
                    "event": "done",
                    "total_tokens": total_tokens,
                    "total_cost": total_cost,
                    "by_agent": by_agent,
                    "by_model": by_model,
                })
        finally:
            if ws:
                await ws.close()
            await client.delete_thread(thread.thread_id)
            await client.delete_assistant(assistant.assistant_id)

    print("\n--- Pipeline complete ---")
    print(f"Total tokens: {total_tokens}")
    print(f"Total cost: ${total_cost:.4f}")
    if total_tokens == 0 and total_cost == 0:
        print("(Usage not in API response — check your Backboard dashboard for token/cost for this run.)")
    print("\nFinal strategy / summary (last agent output):")
    print(content_so_far[-2000:] if len(content_so_far) > 2000 else content_so_far)


async def main() -> None:
    print("Backboard Startup Pipeline")
    print("For live usage in the browser: run 'python usage_server.py' first, then open http://localhost:8766")
    print("Enter your startup idea (one or more lines), then press Enter twice to run.\n")
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip() == "" and lines:
            break
        if line.strip():
            lines.append(line)
    idea = "\n".join(lines).strip() or "A platform that connects local farmers with restaurants."
    await run_startup_pipeline(idea)


if __name__ == "__main__":
    asyncio.run(main())
