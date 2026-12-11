import asyncio
import aiohttp
import json
from utils.logger import logger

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

async def rewrite_module(file_path, dependencies):
    with open(file_path, "r", encoding="utf-8") as f:
        code = f.read()
        
    deps_str = ", ".join(dependencies) if dependencies else "None"
    prompt = f"""
    You are an expert Python architect. Refactor the following module to use best practices,
    including type hints, proper error handling, and efficient logic.
    
    Dependencies: {deps_str}
    Code:
    {code}
    
    Return ONLY the refactored Python code.
    """
    
    new_code = await ask_llm(prompt)
    if new_code and new_code.strip() != code.strip():
        return new_code
    return None

async def main():
    from dependency_graph import DependencyAnalyzer
    analyzer = DependencyAnalyzer()
    graph = analyzer.analyze_all()
    analyzer.save_graph()
    
    # Rewrite each module in order of dependencies (leaves first)
    for file, deps in graph.items():
        logger.info(f"🔄 Rewriting {file}...")
        new_code = await rewrite_module(file, deps)
        if new_code:
            with open(f"{file}.new", "w", encoding="utf-8") as f:
                f.write(new_code)
            logger.info(f"✅ Generated {file}.new")
        else:
            logger.warning(f"⚠️ No changes for {file}.")

if __name__ == "__main__":
    asyncio.run(main())
