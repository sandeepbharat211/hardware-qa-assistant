
# Hardware Q&A Assistant

An AI-powered chatbot that answers questions about Linux system hardware using real system information.

**NxtWave AI Engineering Assignment – Problem 2**

## Overview

This project uses a local Qwen 2.5 model through Ollama to understand natural-language hardware questions.

It selects approved Python tools to collect CPU, RAM, storage and GPU information.

## Features

- CPU model, cores, threads and architecture.
- Total, used and available RAM.
- Storage device information and sizes.
- Detected GPU information.
- Natural-language question handling.
- Context-aware follow-up questions.
- Rejection of unsupported questions.
- Local AI inference using Ollama.
- Automated testing with pytest.

## Technology Stack

- Python
- Ollama
- Qwen 2.5 (1.5B)
- Linux / WSL2
- Pytest
- Git

## Project Structure

- services/ – AI assistant logic.
- tools/ – CPU, memory, storage and GPU collectors.
- tests/ – Automated tests.
- main.py – Hardware information entry point.
- test_ollama_tools.py – Native Ollama tool-calling experiment.
- requirements.txt – Python dependencies.

## How It Works

1. User asks a hardware-related question.
2. Local Qwen AI identifies the required information.
3. Python validates the selected tool against an allowlist.
4. The approved function collects hardware information.
5. The assistant returns a readable response.

## Safety and Privacy

- Only predefined Python functions are allowed.
- No arbitrary shell commands are executed by the AI.
- Hardware commands are read-only.
- Subprocess calls use timeouts.
- Tool names are validated before execution.
- Local Ollama inference avoids sending questions to an external AI API.
- Secrets are excluded through .gitignore.

## Installation

1. Install Python 3 and Ollama.
2. Download the model using: `ollama pull qwen2.5:1.5b`
3. Create a virtual environment: `python3 -m venv .venv`
4. Activate it: `source .venv/bin/activate`
5. Install dependencies: `pip install -r requirements.txt`

Make sure Ollama is running and accessible from Linux.

## Run the Assistant

`python -m services.assistant`

Example questions:

- Can you tell me about my processor?
- How much memory is available?
- Which GPU is detected?
- Show me all my disks.

Type `exit` to quit.

## Run Tests

`pytest -v`

Current result: 8 tests passed.

## Limitations

- Hardware visibility depends on the operating system.
- WSL2 may report virtualized rather than physical hardware.
- Physical GPU and SSD details may not always be available.
- RAM reported inside WSL2 may differ from host physical RAM.
- The assistant avoids guessing when information is unavailable.

## Future Improvements

- Native structured tool-calling integration in the main assistant.
- Improved hardware detection across Linux distributions.
- More comprehensive tests.
- Support for additional hardware components.

---

Developed as part of the NxtWave AI Engineering assignment.
