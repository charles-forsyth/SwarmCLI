import json
import logging
import asyncio
import re
import argparse
import random
from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, ListView, ListItem, Label, Button, TextArea
from textual.containers import Horizontal, Vertical
from textual.binding import Binding
from database import Bot, session
import ai_client

# --- Logging Setup ---
logging.basicConfig(
    level="INFO",
    filename="bots_chat_collaborator.log",
    filemode="w",
    format="%(asctime)s - %(levelname)s - %(message)s"
)

class BotList(ListView):
    def on_mount(self) -> None:
        self.border_title = "Bot Team"
        self.refresh_bots()

    def refresh_bots(self):
        self.clear()
        bots = session.query(Bot).all()
        for bot in bots:
            self.append(ListItem(Label(bot.name)))

class BotChatCollaboratorApp(App):
    CSS_PATH = "style.css"
    BINDINGS = [Binding("q", "quit", "Quit")]

    def __init__(self, llm_provider="ollama"):
        super().__init__()
        self.llm_provider = llm_provider
        self.bot_workers = []
        self.chat_history = []
        self.action_lock = asyncio.Lock()
        logging.info(f"Application started with LLM provider: {self.llm_provider}")

    def compose(self) -> ComposeResult:
        yield Header()
        yield Horizontal(
            Vertical(
                BotList(id="bot_list"),
                Label("Overall Goal:"),
                TextArea(id="goal_input", classes="goal-input"),
                Button("Load Default Team", id="load_bots"),
                id="left-pane"
            ),
            Vertical(
                Label("Team Chat"),
                ListView(id="team_chat"),
                id="middle-pane"
            ),
            Vertical(
                Label("Workspace: collaboration.md"),
                TextArea(id="file_editor", language="markdown"),
                Horizontal(
                    Button("Start Collaboration", id="start_work"),
                    Button("Stop Collaboration", id="stop_work"),
                    Button("Export Document", id="export_doc"),
                ),
                id="right-pane"
            )
        )
        yield Footer()

    def on_mount(self) -> None:
        self.query_one("#load_bots").press()
        goal_input = self.query_one("#goal_input", TextArea)
        default_goal = (
            "Create a comprehensive, user-friendly guide in Markdown format on how to access and run research on a High-Performance Computing (HPC) cluster."
        )
        goal_input.load_text(default_goal)

    async def run_bot_worker(self, bot: Bot):
        """The main asynchronous chat loop for an individual bot."""
        while True:
            try:
                goal = self.query_one("#goal_input").text
                if not goal:
                    await asyncio.sleep(5)
                    continue

                chat_history_str = "\n".join(self.chat_history[-10:]) # Get last 10 messages
                file_content = self.query_one("#file_editor").text
                
                model_name = "gemini-1.5-pro-latest" if self.llm_provider == "gemini" else "llama3.2:latest"
                
                response = await ai_client.generate_chat_message(
                    self.llm_provider, model_name, bot, goal, chat_history_str, file_content
                )
                
                self.log_chat_message(bot.name, response)

                if "[PROPOSE_ACTION]" in response:
                    async with self.action_lock:
                        self.log_chat_message("SYSTEM", f"{bot.name} is taking action...")
                        change_response = await ai_client.generate_file_change(
                            self.llm_provider, model_name, bot, goal, chat_history_str, file_content
                        )
                        self.process_bot_change(bot, change_response)

                await asyncio.sleep(random.randint(5, 10))

            except asyncio.CancelledError:
                break
            except Exception as e:
                self.log_chat_message("SYSTEM", f"Error in {bot.name} worker: {e}")
                await asyncio.sleep(15)

    def process_bot_change(self, bot, response: str):
        try:
            action, content = response.split("\nCONTENT:\n", 1)
            action = action.replace('ACTION: ', '').strip()
            if action == "REPLACE":
                self.query_one("#file_editor").load_text(content)
                self.log_chat_message("SYSTEM", f"{bot.name} updated the file.")
            else:
                 self.log_chat_message("SYSTEM", f"{bot.name} proposed an unknown action: {action}")
        except ValueError:
            self.log_chat_message("SYSTEM", f"{bot.name} sent a malformed change proposal.")

    def log_chat_message(self, sender, message):
        chat_log = self.query_one("#team_chat", ListView)
        chat_log.mount(ListItem(Label(f"[{sender}]: {message}")))
        self.chat_history.append(f"[{sender}]: {message}")
        chat_log.scroll_end(animate=False)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "load_bots":
            try:
                with open("bots.json", "r") as f:
                    bots_data = json.load(f)
                session.query(Bot).delete()
                for bot_data in bots_data:
                    bot = Bot(name=bot_data["name"], role=bot_data.get("role") or bot_data.get("persona", ""))
                    session.add(bot)
                session.commit()
                self.query_one(BotList).refresh_bots()
                self.log_chat_message("SYSTEM", "Default bot team loaded.")
            except FileNotFoundError:
                self.log_chat_message("SYSTEM", "ERROR: bots.json not found.")
        elif event.button.id == "start_work":
            if not self.bot_workers:
                self.log_chat_message("SYSTEM", "Starting collaboration...")
                bots = session.query(Bot).all()
                for bot in bots:
                    worker = asyncio.create_task(self.run_bot_worker(bot))
                    self.bot_workers.append(worker)
            else:
                self.log_chat_message("SYSTEM", "Collaboration is already running.")
        elif event.button.id == "stop_work":
            if self.bot_workers:
                self.log_chat_message("SYSTEM", "Stopping collaboration...")
                for worker in self.bot_workers:
                    worker.cancel()
                self.bot_workers = []
            else:
                self.log_chat_message("SYSTEM", "Collaboration is not running.")
        elif event.button.id == "export_doc":
            try:
                content = self.query_one("#file_editor", TextArea).text
                with open("collaboration_output.md", "w") as f:
                    f.write(content)
                self.log_chat_message("SYSTEM", "Document exported to collaboration_output.md")
            except Exception as e:
                self.log_chat_message("SYSTEM", f"Error exporting document: {e}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="A TUI-based chat and collaboration environment for AI bots.")
    parser.add_argument("--llm", type=str, default="ollama", choices=["gemini", "ollama"],
                        help="The language model provider to use.")
    args = parser.parse_args()

    app = BotChatCollaboratorApp(llm_provider=args.llm)
    app.run()
