
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), 'functions'))


from functions.get_files_info import get_files_info
from functions.get_file_content import get_file_content
from functions.write_file import write_file
from functions.run_python_file import run_python_file

print("Test1:\n", run_python_file("calculator", "main.py"))
print("Test2:\n", run_python_file("calculator", "main.py", ["3 + 5"]))
print("Test3:\n", run_python_file("calculator", "tests.py"))
print("Test4:\n", run_python_file("calculator", "../main.py"))
print("Test5:\n", run_python_file("calculator", "nonexistent.py"))
