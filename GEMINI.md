# Project: Bot Chat Collaborator

## Project Overview

This project is a Python-based Terminal User Interface (TUI) application that facilitates real-time collaboration between a team of AI bots. The application, built with the `textual` library, provides a chat-like interface where different AI personas (defined in `bots.json`) work together to create or modify a single document (`collaboration_output.md`).

The core functionality involves:
- A TUI with panes for bot team management, a live chat, and a file editor.
- A team of AI bots, each with a specific role (e.g., programmer, writer, reviewer).
- The ability to use either Google's Gemini or a local Ollama instance as the backend for the AI bots.
- A main loop where bots "chat" to discuss a goal, and one bot can propose and execute a change to the shared document.

## Building and Running

This is a Python application. To run it, you will need to have Python installed, along with the required libraries.

**1. Install Dependencies:**

While there is no `requirements.txt` file, based on the imports, the key dependencies are:
- `textual`
- `sqlalchemy`
- `google-generativeai`

You can install them using pip:
```bash
pip install textual sqlalchemy google-generativeai
```

**2. Set up Environment Variables:**

If you are using the Gemini provider, you need to set the `GEMINI_API_key` environment variable:
```bash
export GEMINI_API_KEY="YOUR_API_KEY"
```

**3. Running the Application:**

The application can be started from the command line. You can choose between the `gemini` or `ollama` LLM provider.

To use Ollama (default):
```bash
python3 main.py
```

To use Gemini:
```bash
python3 main.py --llm gemini
```

## Development Conventions

- **Code Style:** The code follows standard Python conventions (PEP 8).
- **Modularity:** The application is logically divided into modules:
    - `main.py`: The main application entry point and TUI layout.
    - `ai_client.py`: Handles all interactions with the LLM providers (Gemini and Ollama).
    - `database.py`: Manages the SQLite database for storing bot information using SQLAlchemy.
- **Configuration:** The bot team is configured through `bots.json`, making it easy to add, remove, or modify bot personas without changing the code.
- **Styling:** The TUI's appearance is defined in `style.css`.
- **Logging:** The application logs its activity to `bots_chat_collaborator.log`.
