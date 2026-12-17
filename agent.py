import os
import pandas as pd
from openai import OpenAI

def build_context(path):
    df=pd.read_csv(path)
    values={c:df[c].dropna().unique()[:20].tolist()
            for c in df.select_dtypes(exclude="number").columns}
    return(
        f"sales.csv has columns {df.columns.tolist()}.\n"
        f"First rows:\n{df.head(3).to_string(index=False)}\n"
        f"Sample text values: {values}\n"
        "Match words in the question to these values (e.g. plurals). "
        "Missing values are unknown, not zero. If all values needed "
        "are missing, say the data cannot answer."
    )

def ask_model(messages):
    client=OpenAI(api_key=os.environ["GROQ_API_KEY"],
                  base_url="https://api.groq.com/openai/v1")
    reply=client.chat.completions.create(
        model="openai/gpt-oss-120b",messages=messages
    ).choices[0].message.content
    return reply.replace("```python","").replace("```","").strip()