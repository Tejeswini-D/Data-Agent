import os
import pandas as pd
from openai import OpenAI
from runner import run_code

client=OpenAI(
    api_key=os.environ["GROQ_API_KEY"],
    base_url="https://api.groq.com/openai/v1",
)

question=input("Ask about sales.csv: ")
columns=pd.read_csv("sales.csv").columns.tolist()

messages = [{"role": "user", "content":
    f"sales.csv has columns {columns}. Write pandas code to answer: "
    f"{question}\n"
    "The code must first print a line starting with 'Assumptions:' "
    "that states how you interpreted the question and what data is "
    "missing, or 'Assumptions: none'. Then print the answer. "
    "If the columns cannot answer the question even approximately, "
    "only print why. Reply with only Python code."}]

for attempt in range(3):
    response=client.chat.completions.create(
        model="openai/gpt-oss-120b", messages=messages)
    reply=response.choices[0].message.content
    code=reply.replace("```python","").replace("``","").strip()
    print(f"\n---Code(attempt{attempt+1}) ---\n{code}\n")
    if input("Run it? (y/n):").lower()!="y":
        break
    ok,output=run_code(code)
    print(output)
    if ok:
        break
    messages.append({"role":"assistant","content":reply})
    messages.append({"role":"user","content":
                     f"that failed with: \n{output}\n Fix it. reply with only python code"})