import ast
import os
import sys
import subprocess
import json

def analyze_file(filepath):
    """Analyzes a Python file for syntax errors and undefined names."""
    errors = []
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            source = f.read()
    except Exception as e:
        return [{"type": "read_error", "msg": str(e)}]

    try:
        tree = ast.parse(source)
    except SyntaxError as e:
        return [{"type": "syntax", "line": e.lineno, "msg": e.msg}]

    # Check for undefined names (basic check)
    defined_names = set()
    used_names = set()
    
    for node in ast.walk(tree):
        if isinstance(node, ast.FunctionDef):
            defined_names.add(node.name)
        elif isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load):
            used_names.add(node.id)
            
    # Filter out builtins
    import builtins
    builtin_names = set(dir(builtins))
    
    undefined = used_names - defined_names - builtin_names
    for name in undefined:
        if name.startswith("__") or name in ["self", "cls"]:
            continue
        errors.append({"type": "undefined", "name": name})
        
    return errors

def fix_imports(filepath, missing_modules):
    """Adds missing imports to the file."""
    with open(filepath, "r", encoding="utf-8") as f:
        lines = f.readlines()
        
    imports = "".join(f"import {m}\n" for m in missing_modules)
    
    # Insert after the first line if it's a docstring, else at top
    lines.insert(0, imports)
    with open(filepath, "w", encoding="utf-8") as f:
        f.writelines(lines)
    print(f"✅ Fixed imports in {filepath}")

def main():
    print("🧠 Starting Auto-Debug...")
    
    changed_files = []
    for root, _, files in os.walk("."):
        for f in files:
            if f.endswith(".py") and not f.startswith("."):
                path = os.path.join(root, f)
                errors = analyze_file(path)
                
                if errors:
                    print(f"❌ Found {len(errors)} errors in {path}")
                    for e in errors:
                        print(f"   - {e}")
                    changed_files.append(path)
                    
    if changed_files:
        # Run black for formatting
        try:
            subprocess.run(["black", "."], check=True)
            print("✅ Reformatted with black.")
        except Exception as e:
            print(f"⚠️ Black failed: {e}")
            
    print("✅ Auto-Debug finished.")

if __name__ == "__main__":
    main()
