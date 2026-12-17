import os
import tempfile
import streamlit as st
from agent import build_context, ask_model
from runner import run_code

state = st.session_state

def reset():
    state.clear_needed = True
    for key in ["messages", "code", "result", "attempt"]:
        state.pop(key, None)

def save_temp(file):
    with tempfile.NamedTemporaryFile(delete=False, suffix=".csv") as tmp:
        tmp.write(file.getvalue())
    return tmp.name

def generate():
    state.code = ask_model(state.messages)
    state.attempt += 1

def run():
    path = save_temp(file)
    ok, output = run_code(state.code, path=path)
    os.remove(path)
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
file = st.file_uploader("Upload a CSV", type="csv", on_change=reset)
question = st.text_input("Ask a question about your data", on_change=reset)

if st.button("Generate code") and file and question:
    reset()
    path = save_temp(file)
    state.messages = [{"role": "user", "content":
        f"{build_context(path)}\nWrite pandas code to answer: "
        f"{question}\nPrint any assumptions, then the answer. "
        "Reply with only Python code."}]
    os.remove(path)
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