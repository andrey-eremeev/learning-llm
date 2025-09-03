import os
from google import genai
from google.genai import types

schema_get_files_info = types.FunctionDeclaration(
    name="get_files_info",
    description="Lists files in the specified directory along with their sizes, constrained to the working directory.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "directory": types.Schema(
                type=types.Type.STRING,
                description="The directory to list files from, relative to the working directory. If not provided, lists files in the working directory itself.",
            ),
        },
    ),
)

def get_files_info(working_directory, directory="."):

    root = os.path.abspath(working_directory)
    full = os.path.abspath(os.path.join(root, directory))

    if not (full == root or full.startswith(root + os.sep)):
        return f'Error: Cannot list "{directory}" as it is outside the permitted working directory'
    if not os.path.isdir(full):
        return f'Error: "{directory}" is not a directory'
    entries = []
    for name in os.listdir(full):
        p = os.path.join(full, name)
        is_dir = os.path.isdir(p)
        size = os.path.getsize(p)
        entries.append(f"- {name}: file_size={size} bytes, is_dir={is_dir}")
    return "\n".join(entries)

