import os
import subprocess

from google import genai
from google.genai import types

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run python file, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path of python file, relative to the working directory.",
            ),
        },
    ),
)

def run_python_file(working_directory, file_path, args=[]):
    root = os.path.abspath(working_directory)
    full = os.path.abspath(os.path.join(root, file_path))

    if not (full == root or full.startswith(root + os.sep)):
        return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
    if not os.path.exists(full):
        return f'Error: File "{file_path}" not found.'
    name, ext = os.path.splitext(file_path)
    if ext != ".py":
        return f'Error: "{file_path}" is not a Python file.'

    command = ["python", file_path]
    if args:
        command.extend(args)

    try:
        result = subprocess.run(
            command,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            timeout=30,
            cwd=working_directory,
            text=True
        )

        output_parts = []

        if result.stdout:
            output_parts.append(f"STDOUT:\n{result.stdout}")
        if result.stderr:
            output_parts.append(f"STDERR:\n{result.stderr}")
        if result.returncode != 0:
            output_parts.append(f"Process exited with code {result.returncode}")
        if not output_parts:
            return "No output produced."


        return "\n".join(output_parts)
    except subprocess.TimeoutExpired:
        print("Execution timed out after 30 seconds.")

    except Exception as e:
        return f"Error: executing Python file: {e}"

