import os
from .config import MAX_CHARS

from google import genai
from google.genai import types

schema_get_file_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Display file content, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="The file path to display, relative to the working directory.",
            ),
        },
    ),
)

def get_file_content(working_directory, file_path):
    root = os.path.abspath(working_directory)
    full = os.path.abspath(os.path.join(root, file_path))
    if not (full == root or full.startswith(root + os.sep)):
        return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
    if not os.path.isfile(full):
        return f'Error: File not found or is not a regular file: "{file_path}"'
    try:
        with open(full, "r") as f:
            file_content_string = f.read(MAX_CHARS)
        return file_content_string
    except Exception as e:
        return f"Error: {e}"
