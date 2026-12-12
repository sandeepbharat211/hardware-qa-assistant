import json
import os
import urllib.request
import urllib.error

from tools.cpu import get_cpu_info
from tools.memory import get_memory_info
from tools.storage import get_storage_info
from tools.gpu import get_gpu_info


# Ollama runs on Windows and is accessed from WSL.
OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://172.28.32.1:11434/api/chat"
)
MODEL = "qwen2.5:1.5b"


# Approved, read-only Python hardware tools.
def collect_cpu():
    return get_cpu_info()


def collect_memory():
    data = get_memory_info()

    if data.get("status") == "success":
        data["total_gib"] = round(data["total_bytes"] / (1024 ** 3), 2)
        data["used_gib"] = round(data["used_bytes"] / (1024 ** 3), 2)
        data["available_gib"] = round(
            data["available_bytes"] / (1024 ** 3), 2
        )

    return data


def collect_storage():
    data = get_storage_info()

    if data.get("status") == "success":
        for device in data.get("devices", []):
            size = device.get("size", 0)
            device["size_gib"] = round(size / (1024 ** 3), 2)
            device["display_size"] = f"{device['size_gib']:.2f} GiB"

    return data


def collect_gpu():
    return get_gpu_info()


ALLOWED_TOOLS = {
    "get_cpu_info": collect_cpu,
    "get_memory_info": collect_memory,
    "get_storage_info": collect_storage,
    "get_gpu_info": collect_gpu
}


conversation_history = []


def call_ollama(messages):
    """Send a request to the local Ollama model."""

    payload = {
        "model": MODEL,
        "messages": messages,
        "stream": False,
        "format": "json",
        "options": {
            "temperature": 0
        }
    }

    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )

    with urllib.request.urlopen(request, timeout=60) as response:
        result = json.loads(response.read().decode("utf-8"))

    return result["message"]["content"]


def detect_expected_tools(question):
    """Fallback keyword-based routing if the AI is unavailable."""

    text = question.lower()
    selected = []

    keywords = {
        "get_cpu_info": [
            "cpu", "processor", "core", "cores",
            "thread", "threads", "architecture"
        ],
        "get_memory_info": ["ram", "memory"],
        "get_storage_info": [
            "storage", "disk", "ssd", "hdd",
            "hard drive", "nvme"
        ],
        "get_gpu_info": [
            "gpu", "graphics", "graphic card", "video card"
        ]
    }

    for tool_name, words in keywords.items():
        if any(word in text for word in words):
            selected.append(tool_name)

    return selected


def select_tools_with_ai(question):
    """Ask Qwen to select the relevant approved hardware tools."""

    system_prompt = """
You are an intent classifier for a Linux hardware assistant.

Available tools:
- get_cpu_info: CPU, processor, cores, threads, architecture.
- get_memory_info: RAM and memory.
- get_storage_info: disks, SSD, HDD, NVMe and storage.
- get_gpu_info: GPU and graphics devices.

Rules:
1. Understand the user's current question and recent conversation.
2. Select only the tools needed to answer the question.
3. Select more than one tool only if the question needs multiple components.
4. For an unrelated question, return an empty tools list.
5. Never invent tool names.
6. Return only valid JSON in this exact structure:
{"tools": ["get_cpu_info"], "reason": "The user asks about CPU"}
"""

    messages = [
        {"role": "system", "content": system_prompt}
    ]

    # Include recent conversation to understand follow-up questions.
    messages.extend(conversation_history[-6:])

    messages.append({
        "role": "user",
        "content": question
    })

    try:
        content = call_ollama(messages)
        result = json.loads(content)

        if not isinstance(result, dict):
            raise ValueError("Invalid AI response")

        tools = result.get("tools", [])

        if not isinstance(tools, list):
            raise ValueError("Invalid tools list")

        # Python validates every selected tool.
        approved = []

        for tool_name in tools:
            if (
                isinstance(tool_name, str)
                and tool_name in ALLOWED_TOOLS
                and tool_name not in approved
            ):
                approved.append(tool_name)

        print("AI selected tools:", approved)
        return approved

    except (
        urllib.error.URLError,
        TimeoutError,
        OSError,
        ValueError,
        KeyError,
        TypeError,
        json.JSONDecodeError
    ) as error:
        print("AI unavailable. Using safe keyword fallback.")
        print("Reason:", error)
        return detect_expected_tools(question)


def get_simple_response(question):
    text = question.lower().strip()

    if text in ["hello", "hi", "hey", "good morning", "good evening"]:
        return (
            "Hello! I am your Hardware Q&A Assistant. "
            "How can I help you?"
        )

    if text in ["help", "what can you do?", "help me"]:
        return (
            "I can answer questions about your computer's:\n"
            "- CPU and processor\n"
            "- RAM and memory\n"
            "- Storage, SSD and HDD\n"
            "- GPU and graphics card\n"
            "Ask me any hardware-related question."
        )

    return None


def format_hardware_answer(results):
    answers = []

    for tool_name, data in results.items():

        if data.get("status") != "success":
            message = data.get("message", "Information not available.")

            if data.get("status") == "not_detected":
                message = data.get(
                    "message",
                    "This hardware information could not be detected."
                )

            answers.append(f"{tool_name}: {message}")
            continue

        if tool_name == "get_cpu_info":
            answers.append(
                "CPU INFORMATION\n"
                f"Processor: {data.get('model', 'Unknown')}\n"
                f"CPU cores: {data.get('cores', 'Unknown')}\n"
                f"Threads: {data.get('threads', 'Unknown')}\n"
                f"Architecture: {data.get('architecture', 'Unknown')}"
            )

        elif tool_name == "get_memory_info":
            answers.append(
                "MEMORY INFORMATION\n"
                f"Total RAM visible to WSL: {data.get('total_gib', 0):.2f} GiB\n"
                f"Used RAM: {data.get('used_gib', 0):.2f} GiB\n"
                f"Available RAM: {data.get('available_gib', 0):.2f} GiB\n"
                "Note: These values describe memory visible inside WSL2."
            )

        elif tool_name == "get_storage_info":
            lines = ["STORAGE INFORMATION"]

            for device in data.get("devices", []):
                name = device.get("name", "Unknown")
                size = device.get("display_size", "Unknown")
                model = device.get("model") or "Unknown"
                lines.append(f"{name}: {size}, model: {model}")

            lines.append(
                "Note: These are storage devices reported by WSL2. "
                "Physical disk details are not confirmed."
            )

            answers.append("\n".join(lines))

        elif tool_name == "get_gpu_info":
            devices = data.get("devices", [])
            lines = ["GPU INFORMATION", "Detected graphics devices:"]

            for device in devices:
                lines.append(f"- {device}")

            lines.append(f"Source: {data.get('source', 'Unknown')}")
            lines.append(
                "Note: WSL2 reports virtualized hardware. "
                "The physical GPU model cannot be confirmed from "
                "this result alone."
            )

            answers.append("\n".join(lines))

    return "\n\n".join(answers)


def answer_question(question):

    if not question.strip():
        return "Please enter a question."

    simple_answer = get_simple_response(question)

    if simple_answer:
        return simple_answer

    # AI understands the question and selects the required tools.
    expected_tools = select_tools_with_ai(question)

    if not expected_tools:
        return (
    "Sorry, I can only answer questions about "
    "CPU, RAM, storage and GPU."
)

    collected_results = {}

    # Python executes only tools from the approved allowlist.
    for tool_name in expected_tools:

        print(f"Executing approved tool: {tool_name}")

        try:
            collected_results[tool_name] = ALLOWED_TOOLS[tool_name]()

        except Exception as error:
            collected_results[tool_name] = {
                "status": "error",
                "message": str(error)
            }

    answer = format_hardware_answer(collected_results)

    conversation_history.append({
        "role": "user",
        "content": question
    })

    conversation_history.append({
        "role": "assistant",
        "content": answer
    })

    return answer


if __name__ == "__main__":
    print("Hardware Q&A Assistant")
    print("Powered by local Qwen AI")
    print("Type 'exit' to quit.\n")

    while True:
        question = input("You: ")

        if question.lower().strip() in ["exit", "quit"]:
            print("Assistant: Goodbye!")
            break

        print("\nAssistant:", answer_question(question), "\n")
