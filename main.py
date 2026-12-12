
from tools.cpu import get_cpu_info
from tools.memory import get_memory_info
from tools.storage import get_storage_info
from tools.gpu import get_gpu_info


def get_all_hardware_info():
    """Collect all available hardware information."""

    hardware_info = {
        "cpu": get_cpu_info(),
        "memory": get_memory_info(),
        "storage": get_storage_info(),
        "gpu": get_gpu_info()
    }

    return hardware_info


def display_hardware_info():
    info = get_all_hardware_info()

    print("\n========== HARDWARE INFORMATION ==========\n")

    for component, details in info.items():
        print(f"\n--- {component.upper()} ---")

        for key, value in details.items():
            print(f"{key}: {value}")

    print("\n==========================================\n")


if __name__ == "__main__":
    display_hardware_info()
