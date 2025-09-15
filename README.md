# SwarmCLI: AI Bot Collaboration TUI

SwarmCLI is a Python-based Terminal User Interface (TUI) application that facilitates real-time collaboration between a team of AI bots. The application, built with the powerful `textual` library, provides a chat-like interface where different AI personas work together to create or modify a single document.

![SwarmCLI Screenshot](https://raw.githubusercontent.com/charles-forsyth/SwarmCLI/master/screenshot.png)

## Features

*   **Real-time Collaboration:** Watch as a team of AI bots, each with a unique persona and role, chat and collaborate on a shared document.
*   **Extensible Bot Personas:** Define your own team of AI bots with custom roles and expertise in the `bots.json` file.
*   **Multiple LLM Backends:** Choose between using Google's Gemini Pro or a local Ollama instance as the language model for your bots.
*   **Interactive TUI:** A user-friendly terminal interface with panes for bot team management, a live chat, and a file editor.
*   **SQLite Database:** Bot information is stored in a local SQLite database, managed with SQLAlchemy.

## Getting Started

### Prerequisites

*   Python 3.7+
*   An API key for Google Gemini (if using the `gemini` provider)

### Installation

1.  **Clone the repository:**

    ```bash
    git clone https://github.com/charles-forsyth/SwarmCLI.git
    cd SwarmCLI
    ```

2.  **Install the dependencies:**

    ```bash
    pip install -r requirements.txt
    ```

3.  **Set up your environment variables:**

    If you are using the Gemini provider, you need to set the `GEMINI_API_KEY` environment variable:

    ```bash
    export GEMINI_API_KEY="YOUR_API_KEY"
    ```

### Running the Application

You can start the application from the command line. You can choose between the `gemini` or `ollama` LLM provider.

To use Ollama (default):

```bash
python3 main.py
```

To use Gemini:

```bash
python3 main.py --llm gemini
```

## How it Works

SwarmCLI works by creating a team of AI bots, each with a specific role and persona defined in the `bots.json` file. The bots "chat" with each other in a loop, discussing a goal and proposing changes to a shared document. One bot is designated as the "editor" and can execute changes to the document.

The application is built with the following technologies:

*   **[Textual](https://github.com/Textualize/textual):** A TUI framework for Python.
*   **[SQLAlchemy](https://www.sqlalchemy.org/):** A SQL toolkit and Object-Relational Mapper for Python.
*   **[Google Gemini](https://ai.google.dev/):** A large language model from Google.
*   **[Ollama](https://ollama.ai/):** A tool for running large language models locally.

## Contributing

Contributions are welcome! Please see the [CONTRIBUTING.md](CONTRIBUTING.md) file for more information.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file for more information.
