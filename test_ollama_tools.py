
import json
import urllib.request

from tools.memory import get_memory_info

URL = "http://172.28.32.1:11434/api/chat"

payload = {
    "model": "qwen2.5:1.5b",
    "messages": [
        {
            "role": "user",
            "content": "How much RAM is available?"
        }
    ],
    "tools": [
        {
            "type": "function",
            "function": {
                "name": "get_memory_info",
                "description": "Get actual available RAM in bytes.",
                "parameters": {
                    "type": "object",
                    "properties": {},
                    "required": []
                }
            }
        }
    ],
    "stream": False,
    "options": {"temperature": 0}
}

request = urllib.request.Request(
    URL,
    data=json.dumps(payload).encode(),
    headers={"Content-Type": "application/json"}
)

with urllib.request.urlopen(request, timeout=60) as response:
    result = json.loads(response.read())

tool_calls = result["message"].get("tool_calls", [])

for call in tool_calls:
    name = call["function"]["name"]

    if name == "get_memory_info":
        data = get_memory_info()

        gib = 1024 ** 3
        available = data["available_bytes"] / gib
        total = data["total_bytes"] / gib

        print("\nActual RAM Information:")
        print(f"Total RAM visible to WSL: {total:.2f} GiB")
        print(f"Available RAM: {available:.2f} GiB")
    else:
        print("Unauthorized tool rejected:", name)

if not tool_calls:
    print("No tool call generated.")

