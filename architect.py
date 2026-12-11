import os
import ast
import aiohttp
import asyncio
import subprocess
from utils.logger import logger

async def ask_llm(prompt):
    """Sends a prompt to a free LLM API and returns the response."""
    url = "https://text.pollinations.ai/" + prompt
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status == 200:
                    return await resp.text()
    except Exception as e:
        logger.error(f"LLM call failed: {e}")
    return None

async def improve_code(file_path):
    """Asks the LLM to improve a specific file."""
    with open(file_path, "r", encoding="utf-8") as f:
        code = f.read()
        
    prompt = f"""
    You are a senior Python developer. Review the following code and fix any bugs or add missing error handling.
    Return ONLY the corrected Python code. No markdown, no explanations.
    
    Code:
    {code}
    """
    
    improved_code = await ask_llm(prompt)
    if improved_code and improved_code.strip() != code.strip():
        # Save to a temporary file for comparison
        new_path = file_path + ".new"
        with open(new_path, "w", encoding="utf-8") as f:
            f.write(improved_code)
        return new_path
    return None

async def generate_tests(file_path):
    """Asks the LLM to generate tests for a file."""
    with open(file_path, "r", encoding="utf-8") as f:
        code = f.read()
        
    prompt = f"""
    Write pytest tests for the following Python code. Return ONLY the test code.
    
    Code:
    {code}
    """
    
    tests = await ask_llm(prompt)
    if tests:
        test_file = f"test_{os.path.basename(file_path)}"
        with open(test_file, "w", encoding="utf-8") as f:
            f.write(tests)
        return test_file
    return None

async def main():
    target = "bot.py" # Only analyze the main file for now
    print(f"🧠 Analyzing {target}...")
    
    # Step 1: Improve code
    new_file = await improve_code(target)
    if new_file:
        print(f"✅ Generated improved version: {new_file}")
        
        # Step 2: Generate tests
        test_file = await generate_tests(new_file)
        if test_file:
            print(f"✅ Generated tests: {test_file}")
            
            # Step 3: Run tests
            try:
                subprocess.run(["pytest", test_file], check=True)
                print("✅ Tests passed!")
                # Replace original with new
                os.replace(new_file, target)
                print(f"🚀 {target} updated successfully.")
            except subprocess.CalledProcessError:
                print("❌ Tests failed. Keeping original.")
                os.remove(new_file)
                if os.path.exists(test_file):
                    os.remove(test_file)

if __name__ == "__main__":
    asyncio.run(main())
