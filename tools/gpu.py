
import subprocess


def get_gpu_info():
    """Collect GPU information using the read-only lspci command."""

    try:
        result = subprocess.run(
            ["lspci"],
            capture_output=True,
            text=True,
            timeout=5,
            check=True
        )

        gpu_devices = []

        for line in result.stdout.splitlines():
            if any(keyword in line.lower()
                   for keyword in ["vga", "3d", "display"]):
                gpu_devices.append(line.strip())

        if not gpu_devices:
            return {
                "status": "not_detected",
                "message": "No GPU information detected."
            }

        return {
            "status": "success",
            "devices": gpu_devices,
            "source": "WSL2 virtualized hardware"
        }

    except (subprocess.SubprocessError, OSError) as error:
        return {
            "status": "error",
            "message": str(error)
        }


if __name__ == "__main__":
    print(get_gpu_info())
