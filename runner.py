import os
import shutil
import subprocess
import tempfile
import uuid

def run_code(code: str, timeout: int=30, paths="sales.csv"):
    if isinstance(paths,str):
        paths=[paths]

    name=f"sandbox-{uuid.uuid4().hex[:8]}"
    folder=tempfile.mkdtemp()
    try:
        os.chmod(folder,0o755)
        for p in paths:
            dest=os.path.join(folder,os.path.basename(p))
            shutil.copy(p,dest)
            os.chmod(dest,0o644)
        command=[
            "docker","run","--rm","--name",name,
            "--network","none",
            "--memory","512m","--cpus","1","--pids-limit","64",
            "--read-only",
            "-v",f"{folder}:/data:ro",
            "agent-sandbox","python","-c",code,
        ]
        try:
            result = subprocess.run(command, capture_output=True,
                                    text=True, encoding="utf-8",
                                    errors="replace", timeout=timeout)
        except subprocess.TimeoutExpired:
            subprocess.run(["docker","rm","-f",name],capture_output=True)
            return False, "code took too long"
    finally:
        shutil.rmtree(folder,ignore_errors=True)
    if result.returncode!=0:
        return False, result.stderr
    return True, result.stdout


