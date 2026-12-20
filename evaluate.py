
from runner import run_code
from agent import build_context, ask_model
tests=[
    ("what is the total revenue: ","4600"),
    ("which region has the highest revenue?","north"),
    ("which product earned the most revenue?","bag"),
    ("How many units were sold in total?", "95"),
    ("Which month had the lowest revenue?", "Feb"),
    ("How many rows have missing revenue?", "1"),
    ("What is the average revenue, ignoring missing values?", "418.18"),
    ("How many Pen units were sold?", "65"),
    ("What is the South region's total revenue?", "1600"),
    ("Which region made the most profit?", "CANNOT"),
    ("What is the average revenue per unit for Bags?", "300"),
    ("Which region sold the most units?", "South"),
    ("By how much did revenue change from Jan to Feb?", "-370"),
    ("What percentage of total revenue came from Books?", "29.35"),
    ("How many regions have total revenue above 1000?", "3"),
    ("Which product had the biggest revenue increase from Jan to Mar?", "Bag"),
    ("Which product sold the most units in Feb?", "Pen"),
    ("What is the median revenue, ignoring missing values?", "300"),
    ("What is the total revenue for Mar in the West region?", "CANNOT"),
    ("How many customers bought Pens?", "CANNOT"),
]

def matches(got,expected):
    try:
        return abs(float(got)-float(expected))<0.01
    except ValueError:
        return got.lower()==expected.lower()

passed=0
context=build_context("sales.csv")
for question, expected in tests:
    prompt = (f"{context}\nWrite pandas code to answer: "
            f"{question}\nThe last printed line must be 'ANSWER: <value>' "
            "with only the value, or 'ANSWER: CANNOT' if the data cannot "
            "answer it. Reply with only Python code.")
    code=ask_model([{"role":"user","content":prompt}])
    ok,output=run_code(code)

    lines=output.strip().splitlines()
    got=lines[-1].replace("ANSWER:","").strip() if ok and lines else "ERROR"
    correct=matches(got,expected)
    passed+=correct
    print(f"{'PASS' if correct else 'FAIL'}|{question}|got{got}")

print(f"\nSCORE: {passed}/{len(tests)}")
