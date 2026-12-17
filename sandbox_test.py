from runner import run_code

tests = {
    "Read the CSV (should work)":
        "print(open('sales.csv').read())",
    "Use the internet (should fail)":
        "import urllib.request; urllib.request.urlopen('https://google.com', timeout=5)",
    "Change the CSV (should fail)":
        "open('sales.csv', 'a').write('hack')",
    "Create a file (should fail)":
        "open('new.txt', 'w').write('hi')",
    "See your project files (should be False)":
        "import os; print(os.path.exists('ask.py'))",
    "Run forever (should time out)":
        "while True: pass",
    "Use too much memory (should fail)":
        "x = bytearray(2 * 1024**3)",
}

for name, code in tests.items():
    ok, output = run_code(code)
    lines = output.strip().splitlines()
    print(f"\n{name}\nSucceeded: {ok}")
    print(lines[-1] if lines else "(no message)")