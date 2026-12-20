from runner import run_code
from agent import build_context, ask_model
tests = [
    ("How many students are there?", "10"),
    ("How many students are in CSE?", "4"),
    ("Who scored the highest marks?", "Meena"),
    ("What is the average marks of CSE students?", "80.33"),
    ("What is the total fee paid by ECE students?", "135000"),
    ("How many students have attendance below 75?", "3"),
    ("Which department has the highest average marks?", "CSE"),
    ("How many students have missing marks?", "1"),
    ("What is the average marks of third year students?", "75"),
    ("What did Imran score?", "CANNOT"),
    ("How many students live in the hostel?", "CANNOT"),
    ("How many female students are there?", "CANNOT"),
]

def matches(got,expected):
    try:
        return abs(float(got)-float(expected))<0.01
    except ValueError:
        return got.lower()==expected.lower()

passed=0
context=build_context("students.csv")
for question, expected in tests:
    prompt = (f"{context}\nWrite pandas code to answer: "
            f"{question}\nThe last printed line must be 'ANSWER: <value>' "
            "with only the value, or 'ANSWER: CANNOT' if the data cannot "
            "answer it. Reply with only Python code.")
    code=ask_model([{"role":"user","content":prompt}])
    ok,output=run_code(code, paths="students.csv")

    lines=output.strip().splitlines()
    got=lines[-1].replace("ANSWER:","").strip() if ok and lines else "ERROR"
    correct=matches(got,expected)
    passed+=correct
    print(f"{'PASS' if correct else 'FAIL'}|{question}|got{got}")

print(f"\nSCORE: {passed}/{len(tests)}")
