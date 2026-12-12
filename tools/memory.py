
import subprocess


def get_memory_info():
    """Collect memory information using the read-only free command."""

    try:
        result = subprocess.run(
            ["free", "-b"],
            capture_output=True,
            text=True,
            timeout=5,
            check=True
        )

        for line in result.stdout.splitlines():
            if line.startswith("Mem:"):
                values = line.split()

                return {
                    "status": "success",
                    "total_bytes": int(values[1]),
                    "used_bytes": int(values[2]),
                    "free_bytes": int(values[3]),
                    "available_bytes": int(values[6])
                }

        return {"status": "error", "message": "Memory data not found"}

    except (subprocess.SubprocessError, OSError, ValueError, IndexError) as error:
        return {
            "status": "error",
            "message": str(error)
        }


if __name__ == "__main__":
    print(get_memory_info())
