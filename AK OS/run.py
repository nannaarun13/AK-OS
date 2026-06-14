from pathlib import Path
import importlib.util
import os
import sys
import traceback
import time

ROOT_DIR = Path(__file__).resolve().parent

BACKEND_DIR = ROOT_DIR / "backend"

LOG_DIR = ROOT_DIR / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

BOOT_LOG = LOG_DIR / "boot.log"


# ==========================================
# LOGGING
# ==========================================

def boot_log(message):
    timestamp = time.strftime("%Y-%m-%d %H:%M:%S")

    text = f"[{timestamp}] {message}"

    print(text)

    try:
        with open(
            BOOT_LOG,
            "a",
            encoding="utf-8"
        ) as file:
            file.write(text + "\n")

    except Exception:
        pass


# ==========================================
# ENVIRONMENT CHECK
# ==========================================

def validate_environment():
    boot_log("Checking environment...")

    if not BACKEND_DIR.exists():
        raise FileNotFoundError(
            f"Backend folder not found: {BACKEND_DIR}"
        )

    backend_run = BACKEND_DIR / "run.py"

    if not backend_run.exists():
        raise FileNotFoundError(
            f"Backend run.py not found: {backend_run}"
        )

    boot_log("Environment OK")


# ==========================================
# LOAD BACKEND
# ==========================================

def load_backend():
    backend_run_path = BACKEND_DIR / "run.py"

    spec = importlib.util.spec_from_file_location(
        "akos_backend_run",
        backend_run_path
    )

    if spec is None or spec.loader is None:
        raise RuntimeError(
            "Unable to load AK OS backend"
        )

    module = importlib.util.module_from_spec(spec)

    sys.modules["akos_backend_run"] = module

    spec.loader.exec_module(module)

    return module


# ==========================================
# BOOT
# ==========================================

def main():
    boot_log("=" * 60)
    boot_log("AK OS BOOT")
    boot_log("=" * 60)

    try:
        validate_environment()

        os.chdir(BACKEND_DIR)

        backend_path = str(BACKEND_DIR)

        if backend_path not in sys.path:
            sys.path.insert(
                0,
                backend_path
            )

        boot_log("Loading backend...")

        module = load_backend()

        boot_log("Backend loaded")

        if not hasattr(module, "main"):
            raise RuntimeError(
                "Backend main() not found"
            )

        boot_log("Starting AK OS...")

        module.main()

    except KeyboardInterrupt:
        boot_log("Shutdown requested")

    except Exception as e:
        boot_log(f"BOOT ERROR: {e}")

        traceback.print_exc()

        try:
            with open(
                LOG_DIR / "boot_error.log",
                "a",
                encoding="utf-8"
            ) as f:
                traceback.print_exc(file=f)

        except Exception:
            pass

        sys.exit(1)

    finally:
        boot_log("AK OS stopped")


# ==========================================
# ENTRY
# ==========================================

if __name__ == "__main__":
    main()