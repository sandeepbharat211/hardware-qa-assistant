
import subprocess


def get_cpu_info():
    """Collect CPU information using the read-only lscpu command."""

    try:
        result = subprocess.run(
            ["lscpu"],
            capture_output=True,
            text=True,
            timeout=5,
            check=True
        )

        cpu_data = {}

        for line in result.stdout.splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                cpu_data[key.strip()] = value.strip()

        return {
            "status": "success",
            "model": cpu_data.get("Model name", "Unknown"),
            "cores": cpu_data.get("Core(s) per socket", "Unknown"),
            "threads": cpu_data.get("CPU(s)", "Unknown"),
            "architecture": cpu_data.get("Architecture", "Unknown")
        }

    except (subprocess.SubprocessError, OSError) as error:
        return {
            "status": "error",
            "message": str(error)
        }


if __name__ == "__main__":
    print(get_cpu_info())
