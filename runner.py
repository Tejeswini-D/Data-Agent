import subprocess
import sys

def run_code(code: str,timeout: int=60):
    try:
        result=subprocess.run(
            [sys.executable, "-c", code],
            capture_output=True, text=True, timeout= timeout
        )
    except subprocess.TimeoutExpired:
        return False, "code took too long"
    if result.returncode!=0:
        return False, result.stderr
    return True, result.stdout

