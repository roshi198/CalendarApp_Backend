from vocal_assistant.vocal_assistant_main.speech_processing import SpeechProcessing
from vocal_assistant.vocal_assistant_main.command_processing import CommandProcessing
from vocal_assistant.vocal_assistant_main.todo_manager import TodoManager
from vocal_assistant.openai_agent import OpenAIAgent

class MainApp:
    def __init__(self):
        self.speech_processor = SpeechProcessing()
        self.command_processor = CommandProcessing()
        self.openai_agent = OpenAIAgent()
        self.todo_manager = TodoManager()

    def run(self):
        while True:
            command = self.speech_processor.listen()
            if command != "":
                gpt_answer = self.openai_agent.get_response(command)
                print(f"ChatGPT Answered: {gpt_answer}")
            

if __name__ == "__main__":
    app = MainApp()
    app.run()
