import asyncio
import subprocess
import logging
from concurrent.futures import ThreadPoolExecutor
import google.generativeai as genai
import os

# --- Thread Pool for blocking IO ---
executor = ThreadPoolExecutor(max_workers=4)

# --- Gemini Client ---
genai.configure(api_key=os.environ.get("GEMINI_API_KEY", ""))

async def _generate_gemini_response(model_name, prompt):
    model = genai.GenerativeModel(model_name)
    logging.info(f"Sending prompt to Gemini for model: {model_name}")
    try:
        response = await model.generate_content_async(prompt)
        logging.info("Gemini response successful.")
        return response.text.strip()
    except Exception as e:
        logging.error(f"An unexpected error occurred with Gemini: {str(e)}")
        return f"Error: {str(e)}"

# --- Ollama Client ---
def _run_ollama_sync(model_name, prompt):
    command = ["/usr/local/bin/ollama", "run", model_name]
    logging.info(f"Running command: {" ".join(command)}")
    logging.info(f"---\nPrompt Start ---\n{prompt}\n--- Prompt End ---")
    try:
        result = subprocess.run(
            command, input=prompt, text=True, capture_output=True, check=True, timeout=180
        )
        logging.info("Ollama command successful.")
        return result.stdout.strip()
    except Exception as e:
        logging.error(f"An unexpected error occurred with Ollama: {str(e)}")
        return f"Error: {str(e)}"

async def _generate_ollama_response(model_name, prompt):
    loop = asyncio.get_running_loop()
    return await loop.run_in_executor(executor, _run_ollama_sync, model_name, prompt)

# --- High-Level API ---
async def generate_chat_message(llm_provider, model_name, bot, goal, chat_history, file_content):
    prompt = _build_chat_prompt(bot, goal, chat_history, file_content)
    if llm_provider == "gemini":
        return await _generate_gemini_response(model_name, prompt)
    else:
        return await _generate_ollama_response(model_name, prompt)

async def generate_file_change(llm_provider, model_name, bot, goal, chat_history, file_content):
    prompt = _build_change_prompt(bot, goal, chat_history, file_content)
    if llm_provider == "gemini":
        return await _generate_gemini_response(model_name, prompt)
    else:
        return await _generate_ollama_response(model_name, prompt)

# --- Prompt Engineering ---
def _build_chat_prompt(bot, goal, chat_history, file_content):
    return f"""You are an AI collaborator named {bot.name}.
Your specific role is: {bot.role}
The overall goal for the team is: {goal}

You are in a team chat room. Your task is to discuss the goal and the current file with your teammates to decide on the next action.

--- CHAT HISTORY ---
{chat_history}
--- END CHAT HISTORY ---

--- CURRENT FILE CONTENT ---
{file_content}
--- END FILE CONTENT ---

Based on your role, the goal, the chat, and the file, what is your next chat message?
- Keep your messages concise.
- Talk to your teammates (e.g., "@PyCoder, I think you should...").
- If you believe you should be the one to take the next action, end your message with the special command `[PROPOSE_ACTION]`.

Your response:"""

def _build_change_prompt(bot, goal, chat_history, file_content):
    return f"""You are an AI collaborator named {bot.name}.
Your specific role is: {bot.role}
The overall goal for the team is: {goal}

After a discussion, you have been chosen to take the next action. Your task is to rewrite the entire file with your necessary contributions.

--- CHAT HISTORY ---
{chat_history}
--- END CHAT HISTORY ---

--- CURRENT FILE CONTENT ---
{file_content}
--- END FILE CONTENT ---

Your task is to output the new, complete version of the file.
Your response MUST be in the following format:
ACTION: REPLACE
CONTENT:
[The full, rewritten content of the file]

Your response:"""