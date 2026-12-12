import os
from pathlib import Path
from sys import argv, exit

from dotenv import load_dotenv
from google import genai
from google.genai import types

if len(argv) < 2:
    print("Usage: python rusty.py <path/to/your/file.any>")
    exit(1)

input_path = Path(argv[1])
if not input_path.is_file():
    print(f"Error: File '{input_path}' not found.")
    exit(1)

load_dotenv()
if not os.getenv("GEMINI_API_KEY"):
    print("Error: GEMINI_API_KEY not found.")
    print("Set it in a .env file like this: GEMINI_API_KEY=\"your_key\"")
    exit(1)

code = input_path.read_text(encoding="utf-8")
client = genai.Client()

system_rules = (
    "You are a code transpiler. Convert the provided source code into idiomatic, "
    "high-performance Rust code with identical behavior and output. "
    "If this code already has mistakes, fix them."
    "Output ONLY valid, raw Rust source code. Do NOT include markdown code blocks "
    "like ```rust, explanations, or conversational text."
    "Make sure that at the end this project has the same meaning and there are no mistakes."
)

print(f"Converting {input_path.name} to Rust...")

response = client.models.generate_content(
    model="gemini-3.5-flash-lite",
    contents=code,
    config=types.GenerateContentConfig(
        system_instruction=system_rules,
        temperature=0.1,
    ),
)


if isinstance(response.text, str):
    rust_code = response.text.strip()
    if rust_code.startswith("```"):
        lines = rust_code.splitlines()
        rust_code = "\n".join(lines[1:-1]) if lines[-1].startswith("```") else "\n".join(lines[1:])

    output_path = input_path.with_suffix(".rs")
    output_path.write_text(rust_code, encoding="utf-8")

    print(f"Done! Saved to {output_path}")
else:
    print("Couldnt receive response.")
    exit(1)
