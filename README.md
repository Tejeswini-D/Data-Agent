# Data Analysis Agent

Ask questions about a CSV file in plain English. An LLM writes pandas code, you review and approve it, and it runs inside an isolated Docker container.

<!-- Replace with your demo: ![demo](demo.gif) or a YouTube link -->
![demo](demo.gif)

## Features

- **Natural-language questions** about any CSV, answered with generated pandas code
- **Human approval step:** the code is shown first and only runs when you click Run
- **Docker sandbox:** generated code runs in a throwaway container with no network access, memory/CPU/process limits and read-only data
- **Automatic retries:** if the code fails, the error is sent back to the model for a fix (up to 3 attempts, each needing your approval)
- **Stated assumptions:** the code prints how it interpreted the question, and says when the data cannot answer it
- **Evaluation suite:** scripts that score the agent on questions with known answers

## How it works

```
Question + data summary
        |
        v
LLM writes pandas code  -->  you review it  -->  Run
                                                   |
                                                   v
                              Docker container (no network, read-only data)
                                                   |
                                  success --> answer shown
                                  failure --> error sent back to LLM (max 3 tries)
```

The model never sees your full dataset. It receives the column names, the first three rows and a sample of the values in text columns.

## Project structure

| File | Purpose |
|---|---|
| `app.py` | Streamlit web app: upload a CSV, ask a question, approve the code |
| `agent.py` | Builds the data summary prompt and calls the LLM |
| `runner.py` | Runs generated code inside the Docker sandbox |
| `Dockerfile` | Recipe for the sandbox image |
| `ask.py` | Command-line version of the agent |
| `evaluate.py` | Evaluation on `sales.csv` (20 questions) |
| `evaluate_students.py` | Evaluation on `students.csv` (12 questions) |
| `sandbox_test.py` | Checks that the sandbox blocks unsafe behaviour |
| `sales.csv`, `students.csv` | Sample datasets |
| `results/` | Saved evaluation outputs |

## Setup

**You need:** Python 3.10+, [Docker Desktop](https://www.docker.com/products/docker-desktop/) (running), and a free [Groq API key](https://console.groq.com/keys).

```bash
git clone <your-repo-link>
cd data-agent

python -m venv venv
venv\Scripts\activate            # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt

docker build -t agent-sandbox .
```

Set your API key (never commit it):

```powershell
# Windows PowerShell (current window only)
$env:GROQ_API_KEY="your-key"
# Windows, permanent (open a new terminal afterwards)
setx GROQ_API_KEY "your-key"
```

```bash
# Mac/Linux
export GROQ_API_KEY="your-key"
```

## Usage

**Web app**

```bash
streamlit run app.py
```

Upload a CSV, type a question, click **Generate code**, read the code, then click **Run** (or **Cancel**).

**Command line**

```bash
python ask.py
```

## Testing the sandbox

```bash
python sandbox_test.py
```

Expected results:

| Test | Expected |
|---|---|
| Read the CSV | Succeeds |
| Use the internet | Fails |
| Modify the CSV | Fails |
| Create a file | Fails |
| See project files | Not visible |
| Infinite loop | Times out |
| Allocate too much memory | Fails |

## Evaluation

Each question has a known correct answer. The agent gets one attempt per question, with no retries, and its final printed answer is compared with the expected value.

| Dataset | Version | Change | Score |
|---|---|---|---|
| sales (20 questions) | v1 | Column names only | 17/20 |
| sales (20 questions) | v3 | Prompt shared with the web app, sample rows and text values added | 18/20 |
| sales (20 questions) | v4 | Rules for blank values and for not substituting measures | 20/20 |
| students (12 questions) | v1 | No changes, unseen dataset | 12/12 |

Notes:

- One expected answer in the sales set was wrong at first (the region with the most units is South, not North). It was corrected after the first run, and the scores above use the corrected answer.
- The prompt was improved using the sales failures, so the sales scores are optimistic. The students set was written afterwards and run once without changes.
- Raw outputs are in `results/`.

Run it yourself:

```powershell
python evaluate.py | Out-File -Encoding utf8 results\latest.txt
```

Free-tier API limits apply (the Groq free plan allowed 100 requests a day for this model when tested), so a full run uses a large share of the daily quota.

## Limitations

- Small test sets (20 and 12 questions on very small datasets), so scores show the approach works but are not a reliable accuracy estimate
- Container isolation is suitable for local use, not for running strangers' code on a public server
- One CSV at a time, with no joins across files
- Answers depend on the LLM and can vary between runs
- Inside the sandbox every file is mounted as `sales.csv`, which the prompt accounts for

## Ideas for next steps

- A larger and harder question set (dates, joins, ambiguous wording)
- Multiple files and charts
- Support for more LLM providers
- Stronger sandboxing and usage limits for public deployment

## Tech stack

Python, pandas, Streamlit, Docker, Groq API (`openai/gpt-oss-120b`)