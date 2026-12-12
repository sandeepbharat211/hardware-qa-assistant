
import subprocess


def get_storage_info():
    """Collect storage information using the read-only lsblk command."""

    try:
        result = subprocess.run(
            [
                "lsblk",
                "-b",
                "-J",
                "-o",
                "NAME,SIZE,TYPE,ROTA,TRAN,MODEL"
            ],
            capture_output=True,
            text=True,
            timeout=5,
            check=True
        )

        import json
        data = json.loads(result.stdout)

        return {
            "status": "success",
            "devices": data.get("blockdevices", []),
            "source": "WSL2 virtualized storage"
        }

    except (subprocess.SubprocessError, OSError, ValueError) as error:
        return {
            "status": "error",
            "message": str(error)
        }


if __name__ == "__main__":
    print(get_storage_info())
