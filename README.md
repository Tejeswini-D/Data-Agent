# Data Analysis Agent

Ask questions about one or more CSV files in plain English. An LLM writes pandas code, you review and approve it, and it runs inside an isolated Docker container.

<!-- Replace with your demo: ![demo](demo.gif) or a YouTube link -->
![demo](demo.gif)

## Features

- **Natural-language questions** about CSV data, answered with generated pandas code
- **Multi-file support:** upload up to 5 CSV files and ask questions that need multiple files
- **Human approval step:** the code is shown first and only runs when approved
- **Docker sandbox:** generated code runs in a throwaway container with no network access, memory/CPU/process limits and read-only data
- **Automatic retries:** if the code fails, the error is sent back to the model for a fix (up to 3 attempts, each needing your approval)
- **Stated assumptions:** the code prints how it interpreted the question, which columns it merged on, and says when the data cannot answer
- **Evaluation suite:** scripts that score the agent on questions with known answers, including joins and unanswerable questions

## How it works

The model never sees your full data. For each file it receives the row count, column names and types, the first three rows and a sample of the values in text columns.

The prompt also tells the model to:

- treat missing values as unknown, not zero (a sum of only blanks is unanswerable)
- never substitute one measure for another (for example, revenue is not profit)
- when combining files, merge on columns that clearly mean the same thing, name them in the assumptions, check for duplicate keys and count unmatched rows
- say so when the files share no sensible column

| File | Purpose |
|---|---|
| `app.py` | Streamlit web app: upload CSVs, ask a question, approve the code |
| `agent.py` | Describes the uploaded files, builds the prompt and calls the LLM |
| `runner.py` | Copies the files into a temporary folder and runs generated code in the Docker sandbox |
| `Dockerfile` | Sandbox image |
| `ask.py` | Command-line version of the agent (single file) |
| `evaluate.py` | Evaluation on `sales.csv` (20 questions) |
| `evaluate_students.py` | Evaluation on `students.csv` (12 questions) |
| `evaluate_multi.py` | Multi-file evaluation on `employees.csv` + `employee_details.csv` (20 questions) |
| `sandbox_test.py` | Checks that the sandbox blocks unsafe behaviour |
| `sales.csv`, `students.csv`, `employees.csv`, `employee_details.csv` | Sample datasets |
| `results/` | Saved evaluation outputs |

## Setup

**You need:** Python 3.10+, [Docker Desktop] (running), and a free [Groq API key].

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

Upload one or more CSV files (up to 5), type a question, click **Generate code**, read the code, then click **Run** (or **Cancel**).

**Command line (single file)**

```bash
python ask.py
```

## Sandbox

Generated code runs in a temporary container started from the `agent-sandbox` image:

- no network access
- 512 MB memory, 1 CPU and a 64-process limit
- read-only root filesystem
- only the uploaded files are visible, mounted read-only under their real names
- 30-second timeout, after which the container is removed

Test it:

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
| List the working directory | Shows only the uploaded files |
| Infinite loop | Times out |
| Allocate too much memory | Fails |

## Evaluation

Each question has a known correct answer, computed by hand. The agent gets one attempt per question, with no retries, and its final printed answer is compared with the expected value. Some questions are deliberately unanswerable from the data, and the correct answer is `CANNOT`.

| Dataset | Version | Change | Score |
|---|---|---|---|
| sales (20 questions) | v1 | Column names only | 17/20 |
| sales (20 questions) | v3 | Prompt shared with the web app, sample rows and text values added | 18/20 |
| sales (20 questions) | v4 | Rules for blank values and for not substituting measures | 20/20 |
| students (12 questions) | v1 | No changes, unseen dataset | 12/12 |
| employees + employee_details (20 questions) | v1 | Multi-file prompt with join rules | 20/20 |

Notes:

- One expected answer in the sales set was wrong at first (the region with the most units is South, not North). It was corrected after the first run, and the scores above use the corrected answer.
- The prompt was improved using the sales failures, so the sales scores are optimistic. The students and employee sets were written afterwards.
- The sales and students scores were recorded before the multi-file prompt rewrite. Re-run `evaluate.py` and `evaluate_students.py` to refresh them.

## Limitations

- Small test sets (12 to 20 questions on very small datasets), so scores show the approach works but are not a reliable accuracy estimate
- Container isolation is suitable for local use, not for running strangers' code on a public server
- CSV files only, up to 5 at a time
- Joins depend on the model choosing the right key columns, so check the stated assumptions
- Answers depend on the LLM and can vary between runs
- No charts yet

## Ideas for next steps

- A larger and harder question set (dates, many-to-many joins, ambiguous wording)
- Charts as output
- Excel and JSON file support
- Support for more LLM providers
- Stronger sandboxing and usage limits for public deployment

## Tech stack

Python, pandas, Streamlit, Docker, Groq API (`openai/gpt-oss-120b`)