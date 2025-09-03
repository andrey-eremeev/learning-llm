import os

from google import genai
from google.genai import types

schema_write_file = types.FunctionDeclaration(
    name="write_file",
    description="Write file function, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path of file to write, relative to the working directory.",
            ),
            "content": types.Schema(
                type=types.Type.STRING,
                description="The content of the file",
            ),
        },
    ),
)

def write_file(working_directory, file_path, content):
    root = os.path.abspath(working_directory)
    full = os.path.abspath(os.path.join(root, file_path))
    if not (full == root or full.startswith(root + os.sep)):
        return f'Error: Cannot write to "{file_path}" as it is outside the permitted working directory'
    if not os.path.exists(full):
        try:
            os.makedirs(full)
        except Exception as e:
            return f"Error: {e}"
    try:
        with open(full, "w") as f:
            f.write(content)
        return f'Successfully wrote to "{file_path}" ({len(content)} characters written)'
    except Exception as e:
        return f"Error: {e}"
