from functions.get_files_info import run_python_file

def run_tests():
    tests = [
        ('run_python_file("calculator", "main.py")', lambda: run_python_file("calculator", "main.py")),
        ('run_python_file("calculator", "main.py", ["3 + 5"])', lambda: run_python_file("calculator", "main.py", ["3 + 5"])),
        ('run_python_file("calculator", "tests.py")', lambda: run_python_file("calculator", "tests.py")),
        ('run_python_file("calculator", "../main.py")', lambda: run_python_file("calculator", "../main.py")),
        ('run_python_file("calculator", "nonexistent.py")', lambda: run_python_file("calculator", "nonexistent.py")),
    ]

    for desc, fn in tests:
        print(desc + ':')
        try:
            print(fn())
        except Exception as e:
            print(f'Error: {e}')
        print()

if __name__ == "__main__":
    run_tests()