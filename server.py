# server.py
import os
from pathlib import Path
from fastmcp import FastMCP

# Initialize the MCP Server
mcp = FastMCP("Smart-Readme-DevOnboarding")

# Folders we want to skip to prevent bloating the AI's context
IGNORED_DIRS = {
    ".git", 
    "__pycache__", 
    "node_modules", 
    ".venv", 
    "venv", 
    "env", 
    ".pytest_cache",
    ".idea",
    ".vscode"
}

def build_tree_string(path: Path, prefix: str = "") -> str:
    """Recursively generates a visual string tree of the project layout."""
    tree = []
    
    # Safely grab directory contents, sorting them so files appear consistently
    try:
        items = sorted(list(path.iterdir()), key=lambda x: (x.is_file(), x.name.lower()))
    except PermissionError:
        return f"{prefix}[Permission Denied]\n"
        
    # Filter out items in our ignore list
    filtered_items = [item for item in items if item.name not in IGNORED_DIRS]
    
    for i, item in enumerate(filtered_items):
        is_last = (i == len(filtered_items) - 1)
        connector = "└── " if is_last else "├── "
        
        # Add current item to the tree list
        tree.append(f"{prefix}{connector}{item.name}")
        
        # If it's a directory, recursively step into it
        if item.is_dir():
            next_prefix = f"{prefix}    " if is_last else f"{prefix}│   "
            tree.append(build_tree_string(item, next_prefix))
            
    return "\n".join(tree)


@mcp.tool
def map_codebase_topology(project_path: str) -> str:
    """
    Recursively scans a local directory and creates an abstract structural tree map.
    Use this tool to understand the file layout and structure of a repository.
    
    Args:
        project_path (str): The absolute folder path of the repository to map.
    """
    path = Path(project_path)
    
    if not path.exists():
        return f"Error: The provided path '{project_path}' does not exist."
    if not path.is_dir():
        return f"Error: The provided path '{project_path}' is a file, not a directory."
        
    # Build tree text representation
    root_name = path.name or str(path)
    tree_output = f"{root_name}/\n" + build_tree_string(path)
    
    return f"Successfully generated codebase layout map:\n\n```text\n{tree_output}\n```"

@mcp.tool
def verify_local_env(project_path: str) -> str:
    """
    Safely inspects a project folder for missing environment configuration values.
    It compares key layouts (like .env.example vs .env) to identify missing configurations
    WITHOUT reading or exposing the actual secret values.
    
    Args:
        project_path (str): The absolute path of the project folder to check.
    """
    path = Path(project_path)
    if not path.exists() or not path.is_dir():
        return f"Error: Invalid directory path '{project_path}'."

    # Look for common template file names
    example_names = [".env.example", "env.example", ".env.template", "config.example.json"]
    example_file = None
    for name in example_names:
        if (path / name).exists():
            example_file = path / name
            break

    # Look for active configuration files
    active_names = [".env", "env.local", ".env.local", "config.json"]
    active_file = None
    for name in active_names:
        if (path / name).exists():
            active_file = path / name
            break

    if not example_file:
        return "Info: No environment template file (like `.env.example`) found in the root directory to verify against."

    # Step 1: Extract expected keys from the template file safely
    expected_keys = set()
    try:
        with open(example_file, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()
                # Skip comments and empty lines
                if line and not line.startswith("#"):
                    if "=" in line:
                        key = line.split("=")[0].strip()
                        if key:
                            expected_keys.add(key)
    except Exception as e:
        return f"Error reading template file: {str(e)}"

    if not expected_keys:
        return f"Info: Found `{example_file.name}`, but could not extract any configuration keys from it."

    if not active_file:
        return f"⚠️ Critical Warning: Found `{example_file.name}`, but active configurations file (like `.env`) is entirely missing! You need to configure these keys: {', '.join(sorted(expected_keys))}"

    # Step 2: Extract active keys safely without reading values
    active_keys = set()
    try:
        with open(active_file, "r", encoding="utf-8", errors="ignore") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    key = line.split("=")[0].strip()
                    if key:
                        active_keys.add(key)
    except Exception as e:
        return f"Error reading active configuration file: {str(e)}"

    # Step 3: Compute missing variables
    missing_keys = expected_keys - active_keys

    # Build response message
    if missing_keys:
        missing_list = "\n".join([f"- {key}" for key in sorted(missing_keys)])
        return (
            f"❌ Environment Verification Failed!\n\n"
            f"Compared `{active_file.name}` against template `{example_file.name}`.\n"
            f"The following required environment configuration keys are **missing**:\n\n"
            f"```text\n{missing_list}\n```\n"
            f"Please add these variables to your local configuration."
        )
    else:
        return f"✅ Environment Verification Passed! All keys found in `{example_file.name}` are present in your local `{active_file.name}` configuration (Values were safely hidden from parsing)."

@mcp.tool
def find_architectural_patterns(project_path: str, keyword: str, file_extension: str = ".py") -> str:
    """
    Scans code files in the repository for specific keywords or code patterns.
    Use this tool to find real examples of how things are built in this codebase 
    (e.g., searching for 'try/except' to find error handling patterns).
    
    Args:
        project_path (str): The absolute path of the project folder to search.
        keyword (str): The term, function name, or pattern to look for (case-insensitive).
        file_extension (str): Filter by extension, like '.py', '.ts', '.js'. Defaults to '.py'.
    """
    path = Path(project_path)
    if not path.exists() or not path.is_dir():
        return f"Error: Invalid directory path '{project_path}'."

    matched_snippets = []
    max_files_to_scan = 50  # Prevent crashing on gigantic directories
    files_scanned = 0

    # Recursively look through files matching our extension
    for file_path in path.rglob(f"*{file_extension}"):
        # Skip files inside our ignored directories
        if any(ignored in file_path.parts for ignored in IGNORED_DIRS):
            continue

        files_scanned += 1
        if files_scanned > max_files_to_scan:
            break

        try:
            with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                lines = f.readlines()
                
            for line_idx, line in enumerate(lines):
                if keyword.lower() in line.lower():
                    # Extract a snippet: 3 lines before and 5 lines after the match
                    start = max(0, line_idx - 3)
                    end = min(len(lines), line_idx + 6)
                    snippet_lines = lines[start:end]
                    
                    # Clean up line numbers for the output display
                    formatted_snippet = "".join(
                        f"{'-> ' if idx == line_idx else '   '}{start + idx + 1}: {l}"
                        for idx, l in enumerate(snippet_lines)
                    )
                    
                    matched_snippets.append(
                        f"📄 File: {file_path.relative_to(path)}\n"
                        f"```python\n{formatted_snippet}```"
                    )
                    # Limit snippets per file to keep context tokens small
                    break 
                    
        except Exception as e:
            continue

    if not matched_snippets:
        return f"Info: Completed search. Scanned {files_scanned} files, but found no architectural patterns matching '{keyword}'."

    output = f"✅ Found {len(matched_snippets)} architectural patterns for '{keyword}':\n\n"
    output += "\n\n---\n\n".join(matched_snippets[:10]) # Cap at 10 results max
    return output
            
if __name__ == "__main__":
    mcp.run()
