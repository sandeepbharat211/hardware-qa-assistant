
from services.assistant import answer_question


def test_empty_question():
    assert answer_question("") == "Please enter a question."


def test_greeting():
    assert "Hello" in answer_question("Hello")


def test_help():
    assert "CPU and processor" in answer_question("help")


def test_unknown_question():
    assert "only answer questions" in answer_question("What is the weather?")


def test_cpu_question():
    answer = answer_question("How many CPU cores do I have?")
    assert "Processor:" in answer
    assert "CPU cores:" in answer


def test_memory_question():
    answer = answer_question("How much RAM is available?")
    assert "Total RAM visible to WSL:" in answer
    assert "Available RAM:" in answer


def test_gpu_question():
    answer = answer_question("Which GPU is detected?")
    assert "Detected graphics devices:" in answer or "unavailable" in answer.lower()

def test_storage_question():
    answer = answer_question("Show me all my disks.")
    assert "STORAGE INFORMATION" in answer
