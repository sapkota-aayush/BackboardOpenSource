"""
Backboard Usage — live token and cost visibility for Backboard apps.

Use with the Backboard SDK: send usage (tokens, cost, by agent/model) to the
local usage server and view it in the UI at http://localhost:8766.

  pip install backboard-usage
  backboard-usage-server   # start UI + WebSocket server
  # In your app: connect to ws://localhost:8765 and send usage JSON.
"""

__version__ = "0.1.0"
