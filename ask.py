import os
import pandas as pd
from openai import OpenAI
from runner import run_code

client=OpenAI(
    api_key=os.environ["GROQ_API_KEY"],
    base_url="https://api.groq.com/openai/v1",
)
df=pd.read_csv("sales.csv")
columns=df.columns.tolist()
values={c:df[c].dropna().unique().tolist()
        for c in df.select_dtypes(exclude="number").columns}
question=input("ask about sales.csv: ")
messages=[{"role":"user","content":
           f"sales.csv has columns {columns}.\n"
           f"First rows:\n{df.head(3).to_string(index=False)}\n"
           f"Values in text columns: {values}\n"
           "Match words in the question to these values (e.g. plurals). "
           "Missing values are unknown, not zero.\n"
           f"Write pandas code to answer: {question}\n"
           "The code must first print a line starting with 'Assumptions:' "
           "that states how you interpreted the question and what data is "
           "missing, or 'Assumptions: none'. Then print the answer. "
           "If the data cannot answer the question, only print why. "
           "Reply with only Python code."}]

for attempt in range(3):
    response=client.chat.completions.create(
        model="openai/gpt-oss-120b", messages=messages)
    reply=response.choices[0].message.content
    code=reply.replace("```python","").replace("```","").strip()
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