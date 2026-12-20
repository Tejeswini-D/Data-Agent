import os
import re
import shutil
import tempfile
import streamlit as st
from agent import build_context, ask_model
from runner import run_code

state = st.session_state
MAX_FILES = 5

def reset():
    for key in ["messages", "code", "result", "attempt"]:
        state.pop(key, None)

def save_files(files):
    folder = tempfile.mkdtemp()
    paths, used = [], set()
    for f in files:
        name = re.sub(r"[^A-Za-z0-9._-]", "_", os.path.basename(f.name))
        base = os.path.splitext(name)[0]
        name = base + ".csv"
        i = 1
        while name in used:
            name = f"{base}_{i}.csv"
            i += 1
        used.add(name)
        path = os.path.join(folder, name)
        with open(path, "wb") as out:
            out.write(f.getvalue())
        paths.append(path)
    return folder, paths

def generate():
    state.code = ask_model(state.messages)
    state.attempt += 1

def run():
    folder, paths = save_files(files)
    ok, output = run_code(state.code, paths=paths)
    shutil.rmtree(folder, ignore_errors=True)
    state.result = (ok, output, state.code)

    if ok or state.attempt >= 3:
        del state.code
    else:
        state.messages += [
            {"role": "assistant", "content": state.code},
            {"role": "user", "content":
                f"That failed:\n{output}\nFix it. Reply with only code."}]
        generate()

st.title("Data Analysis Agent")
files = st.file_uploader("Upload one or more CSV files", type="csv",
                         accept_multiple_files=True, on_change=reset)
question = st.text_input("Ask a question about your data", on_change=reset)

if files and len(files) > MAX_FILES:
    st.error(f"Please upload at most {MAX_FILES} files.")
    st.stop()

if st.button("Generate code") and files and question:
    reset()
    folder, paths = save_files(files)
    context = build_context(paths)
    shutil.rmtree(folder, ignore_errors=True)
    state.messages = [{"role": "user", "content":
        f"{context}\nWrite pandas code to answer: {question}\n"
        "Print any assumptions, then the answer. "
        "Read files by the exact names listed. "
        "Reply with only Python code."}]
    state.attempt = 0
    generate()

if "result" in state:
    ok, output, ran = state.result
    st.subheader("Result" if ok else "That attempt failed")
    st.code(ran, language="python")
    if ok:
        st.text(output)
    else:
        st.error(output)

if "code" in state:
    st.subheader(f"Review before running (attempt {state.attempt} of 3)")
    st.code(state.code, language="python")
    left, right = st.columns(2)
    left.button("Run", on_click=run)
    right.button("Cancel", on_click=reset)