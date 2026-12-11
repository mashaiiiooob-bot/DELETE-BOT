import os
import json
import asyncio
import subprocess
import aiohttp
from utils.logger import logger

MEMORY_FILE = "architect_memory.json"

def load_memory():
    if os.path.exists(MEMORY_FILE):
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    return {"errors": [], "fixes": [], "tests": []}

def save_memory(data):
    with open(MEMORY_FILE, "w") as f:
        json.dump(data, f, indent=2)

async def ask_llm(prompt):
    url = "https://text.pollinations.ai/" + prompt
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status == 200:
                    return await resp.text()
    except Exception as e:
        logger.error(f"LLM error: {e}")
    return None

class CriticAgent:
    async def analyze(self, file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            code = f.read()
            
        prompt = f"""
        You are a strict code reviewer. Analyze the following Python code and list ALL bugs, logic errors, and missing edge cases.
        Return a JSON array of issues, each with 'line' (approximate) and 'issue' (description).
        
        Code:
        {code}
        """
        response = await ask_llm(prompt)
        if response:
            try:
                return json.loads(response)
            except:
                return [{"issue": response}]
        return []

class CoderAgent:
    async def fix(self, file_path, issues):
        with open(file_path, "r", encoding="utf-8") as f:
            code = f.read()
            
        issues_text = "\n".join([f"- {i.get('issue', '')}" for i in issues])
        
        prompt = f"""
        You are an expert Python developer. Fix the following issues in the code.
        Return ONLY the corrected Python code.
        
        Issues to fix:
        {issues_text}
        
        Code:
        {code}
        """
        return await ask_llm(prompt)

class TesterAgent:
    async def generate_tests(self, file_path):
        with open(file_path, "r", encoding="utf-8") as f:
            code = f.read()
            
        prompt = f"""
        Write comprehensive pytest tests for this Python code. Return ONLY the test code.
        
        Code:
        {code}
        """
        return await ask_llm(prompt)
        
    async def run_tests(self, test_file):
        try:
            subprocess.run(["pytest", test_file, "-v"], check=True)
            return True
        except subprocess.CalledProcessError:
            return False

async def run_architect(target_file="bot.py"):
    memory = load_memory()
    logger.info(f"🔍 Analyzing {target_file}...")
    
    # 1. Critic Agent finds issues
    critic = CriticAgent()
    issues = await critic.analyze(target_file)
    if not issues:
        logger.info("✅ No issues found.")
        return
        
    logger.info(f"⚠️ Found {len(issues)} issues.")
    memory["errors"].extend(issues)
    save_memory(memory)
    
    # 2. Coder Agent fixes them
    coder = CoderAgent()
    fixed_code = await coder.fix(target_file, issues)
    if not fixed_code:
        logger.error("❌ Coder failed to generate a fix.")
        return
        
    temp_file = target_file + ".fixed"
    with open(temp_file, "w", encoding="utf-8") as f:
        f.write(fixed_code)
        
    # 3. Tester Agent generates and runs tests
    tester = TesterAgent()
    test_code = await tester.generate_tests(temp_file)
    if test_code:
        test_file = f"test_{os.path.basename(target_file)}"
        with open(test_file, "w", encoding="utf-8") as f:
            f.write(test_code)
            
        passed = await tester.run_tests(test_file)
        if passed:
            logger.info("✅ Tests passed! Applying fix.")
            os.replace(temp_file, target_file)
            memory["fixes"].append({"file": target_file, "issues": len(issues)})
            save_memory(memory)
        else:
            logger.warning("❌ Tests failed. Reverting.")
            os.remove(temp_file)
            os.remove(test_file)
    else:
        logger.warning("⚠️ No tests generated. Applying fix without tests.")
        os.replace(temp_file, target_file)

if __name__ == "__main__":
    asyncio.run(run_architect())
