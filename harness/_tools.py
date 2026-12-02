from google.genai import types

TOOLS_SCHEMA = [
    types.Tool(
        function_declarations=[
            types.FunctionDeclaration(
                name="write_file",
                description="Create or overwrite a file in the sandbox workspace.",
                parameters=types.Schema(
                    type="OBJECT",
                    properties={
                        "path": types.Schema(type="STRING"),
                        "content": types.Schema(type="STRING"),
                    },
                    required=["path", "content"],
                ),
            ),
            types.FunctionDeclaration(
                name="run_command",
                description="Execute a shell command inside the sandbox.",
                parameters=types.Schema(
                    type="OBJECT",
                    properties={
                        "command": types.Schema(type="STRING"),
                    },
                    required=["command"],
                ),
            ),
        ]
    )
]