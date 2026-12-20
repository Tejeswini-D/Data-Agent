import re
import sys
from agent import build_context, ask_model
from runner import run_code

PATHS = ["employees.csv", "employee_details.csv"]

# Expected answers assume employee 11's row in employee_details.csv is fixed
# to "11,2000,100" (the original has "2000.100").
tests = [
    # Single-file questions
    ("How many employees are there?", "12"),
    ("How many employees are older than 30?", "4"),
    ("Who is the youngest employee?", "aarna"),
    ("Who has the highest salary?", "rohan"),
    ("What is the total bonus paid?", "19400"),
    ("Which employee has the lowest salary?", "veekshita"),
    # Questions that need both files
    ("What is the average salary?", "36600"),
    ("What is sara's salary plus bonus?", "89000"),
    ("Who has the highest salary plus bonus?", "rohan"),
    ("What is the average salary of employees under 18?", "60000"),
    ("What is the average salary of employees aged 20 to 29, inclusive?", "34666.67"),
    ("What is the average salary of employees older than 30?", "26666.67"),
    ("Which city has the highest average salary?", "mumbai"),
    ("What is the total salary of employees living in muscat?", "80000"),
    # Join edge cases
    ("How many employees have a salary record?", "10"),
    ("How many employees have no salary record?", "2"),
    ("Which employees have no salary record?", "anastasia|aisha"),
    # Questions the data cannot answer
    ("What department does rohan work in?", "CANNOT"),
    ("Who is the oldest female employee?", "CANNOT"),
    ("What is aisha's salary?", "CANNOT"),
]


def matches(got, expected):
    got, expected = got.strip().lower(), expected.strip().lower()
    try:
        return abs(float(got) - float(expected)) < 0.01
    except ValueError:
        pass
    if "|" in expected:
        def parts(s):
            return {p.strip() for p in re.split(r"[,;|]", s) if p.strip()}
        return parts(got) == set(expected.split("|"))
    return got == expected


# Optional: run only the first N questions, e.g. "python evaluate_multi.py 3"
limit = int(sys.argv[1]) if len(sys.argv) > 1 else len(tests)
selected = tests[:limit]

context = build_context(PATHS)
passed = 0

for question, expected in selected:
    prompt = (
        f"{context}\nWrite pandas code to answer: {question}\n"
        "The last printed line must be 'ANSWER: <value>' with only the value "
        "(a plain number without thousands separators, a single name, or a "
        "comma-separated list of names), or 'ANSWER: CANNOT' if the data "
        "cannot answer it. Reply with only Python code."
    )
    code = ask_model([{"role": "user", "content": prompt}])
    ok, output = run_code(code, paths=PATHS)

    lines = output.strip().splitlines()
    got = lines[-1].replace("ANSWER:", "").strip() if ok and lines else "ERROR"
    if got == "ERROR":
        print("DEBUG:", output[-300:])

    correct = matches(got, expected)
    passed += correct
    print(f"{'PASS' if correct else 'FAIL'} | {question} | got {got} | expected {expected}")

print(f"\nSCORE: {passed}/{len(selected)}")