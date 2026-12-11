import os
import ast
import subprocess
import time
from pathlib import Path

def run(cmd):
    print(f"$ {' '.join(cmd)}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print(f"⚠️ {result.stderr.strip()}")
    return result

def check_syntax(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            ast.parse(f.read())
        return True
    except SyntaxError as e:
        print(f"❌ Syntax error in {filepath}: {e}")
        return False

def main():
    print("🧹 Cleaning up the project...")
    
    # 1. Find and validate all .py files
    bad_files = []
    for root, _, files in os.walk("."):
        if ".git" in root: continue
        for f in files:
            if f.endswith(".py"):
                path = os.path.join(root, f)
                if not check_syntax(path):
                    bad_files.append(path)
                    
    # 2. Try to fix bad files with black and autoflake
    if bad_files:
        print(f"🛠 Found {len(bad_files)} bad files. Trying to fix...")
        run(["pip", "install", "black", "autoflake"])
        for f in bad_files:
            run(["black", f])
            run(["autoflake", "--in-place", "--remove-all-unused-imports", f])
            if not check_syntax(f):
                print(f"⚠️ Could not fix {f}. It will remain in the commit but may be broken.")
                
    # 3. Git add, commit, and push
    print("📦 Staging and committing changes...")
    run(["git", "add", "."])
    
    # Check if there are changes
    status = run(["git", "status", "--porcelain"])
    if not status.stdout.strip():
        print("✅ No changes to commit.")
    else:
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        run(["git", "commit", "-m", f"🚀 Ultimate Auto-Fix & Cleanup ({timestamp})"])
        
    print("📤 Pushing to main...")
    run(["git", "push", "origin", "main"])
    
    # 4. Trigger workflow restart
    print("🔄 Triggering workflow restart...")
    run(["git", "commit", "--allow-empty", "-m", f"🔄 Restart Workflows ({timestamp})"])
    run(["git", "push", "origin", "main"])
    
    print("✅ Done! Check GitHub Actions for the new run.")

if __name__ == "__main__":
    main()
