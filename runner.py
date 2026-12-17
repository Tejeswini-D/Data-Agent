import os
import subprocess
import uuid

def run_code(code : str , timeout : int = 60, path : str="sales.csv"):
    name=f"sandbox-{uuid.uuid4().hex[:8]}"
    csv_path=os.path.abspath(path)
    command=[
        "docker","run","--rm","--name", name,
        "--network","none",
        "--memory","512m","--cpus","1","--pids-limit","64",
        "--read-only",
        "-v",f"{csv_path}:/data/sales.csv:ro",
        "agent-sandbox","python","-c",code,
    ]
    try:
        result=subprocess.run(command,capture_output=True,
                              text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        subprocess.run(["docker","rm","-f",name],capture_output=True)
        return False, "code took too long"

    if result.returncode!=0:
        return False, result.stderr
    return True, result.stdout


