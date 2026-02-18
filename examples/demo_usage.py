"""
Demo: send fake usage to the local usage server so you can see the UI update.
No Backboard API key needed.

Run this after starting the server and opening the UI (see README).

  python examples/demo_usage.py
"""
import asyncio
import json
import os

try:
    import websockets
except ImportError:
    print("Install websockets: pip install websockets")
    raise SystemExit(1)

WS_URL = os.environ.get("USAGE_WS_URL", "ws://localhost:8765")


async def main():
    print("Connecting to", WS_URL, "...")
    try:
        async with websockets.connect(WS_URL) as ws:
            print("Connected. Sending demo usage (3 agents)...")

            by_agent = {}
            by_model = {}
            total_tokens = 0
            total_cost = 0.0

            steps = [
                ("Idea Analyzer", "openai/gpt-4o", 300, 0.003),
                ("Market Researcher", "openai/gpt-4o-mini", 800, 0.0005),
                ("Strategy Planner", "anthropic/claude-3-7-sonnet-20250219", 1200, 0.012),
            ]
            for agent_name, model, tokens, cost in steps:
                total_tokens += tokens
                total_cost += cost
                by_agent[agent_name] = by_agent.get(agent_name, {"tokens": 0, "cost": 0.0})
                by_agent[agent_name]["tokens"] += tokens
                by_agent[agent_name]["cost"] += cost
                by_model[model] = by_model.get(model, {"tokens": 0, "cost": 0.0})
                by_model[model]["tokens"] += tokens
                by_model[model]["cost"] += cost

                await ws.send(json.dumps({
                    "event": "usage",
                    "agent": agent_name,
                    "total_tokens": total_tokens,
                    "total_cost": round(total_cost, 4),
                    "by_agent": by_agent,
                    "by_model": by_model,
                }))
                print(f"  Sent: {agent_name} -> {tokens} tokens, ${cost:.4f}")
                await asyncio.sleep(0.8)

            await ws.send(json.dumps({
                "event": "done",
                "total_tokens": total_tokens,
                "total_cost": round(total_cost, 4),
                "by_agent": by_agent,
                "by_model": by_model,
            }))
            print("Sent: done")
            print(f"\nDemo complete. Total: {total_tokens} tokens, ${total_cost:.4f}")
            print("Check the UI at http://localhost:8766")

    except Exception as e:
        print("Error:", e)
        print("\nStart the server first: backboard-usage-server")
        raise SystemExit(1)


if __name__ == "__main__":
    asyncio.run(main())
