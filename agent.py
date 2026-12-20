import os
import pandas as pd
from openai import OpenAI as OI

def describe(path):
    df=pd.read_csv(path)
    values={c: df[c].dropna().unique()[:20].tolist()
            for c in df.select_dtypes(exclude="number").columns}
    return(
        f"File '{os.path.basename(path)}': {len(df)} rows\n"
        f"Columns and types: {df.dtypes.astype(str).to_dict()}\n"
        f"First rows:\n{df.head(3).to_string(index=False)}\n"
        f"Sample text values: {values}\n"
    )

def build_context(paths):
    if isinstance(paths,str):
        paths=[paths]

    files="\n".join(describe(p) for p in paths)
    return(
        "the files below are in the current directory."
        "read them with pd.read_csv('<exact file name>').\n\n"
        f"{files}\n"
        "match words in the question to the listed values(eg: plurals)"
        "missing values are unknown, not zero. if all values needed are missing"
        "say the data cannot answer"
        "never substitute one measure for another: revenue is not profit"
        "and without cost data profit cant be answered"
        "before summing drop missing valyes and check whether any remain"
        "a sum of only blanks must be reported as unanswerable not 0"
        "use sum(min_count=1)"
        "to combine files, merge on columns that clearly mean the same thing and name"
        "those columns in your assumptions."
        "before merging check for duplicate keys, which can multiply rows and inflate"
        "sumd, and check how many rows have no match in the other file"
        "if the files share no sensible column say the question cannotr be answered"
        "Use plain ASCII characters only in printed text (a normal "
        "hyphen '-', never special dashes or symbols). Print each "
        "assumption on its own line starting with '- ', and give the "
        "final answer on one clear line."
        "When printing lists or collections, convert NumPy values to "
        "plain Python values first (use .tolist() or int()/float()), so "
        "output never shows 'np.int64(...)'.""
    )

def ask_model(messages):
    client=OI(api_key=os.environ["GROQ_API_KEY"],
              base_url="https://api.groq.com/openai/v1")
    reply=client.chat.completions.create(
        model="openai/gpt-oss-120b",messages=messages
    ).choices[0].message.content
    return reply.replace("```python","").replace("```","").strip()