import os
from datetime import date

from google import genai

from tools import DECLARATIONS, FUNCTIONS

client = genai.Client()
history = []


def handle(request):
    #adding the user input to history and passing entire history as input
    history.append({"type": "user_input", "content": [{"type": "text", "text": request}]})

    # The agent loop (a common pattern): ask, run the tools, send results, repeat.
    # The limit of 5 is our choice, so it can never loop forever.
    for turn in range(5):
        interaction = client.interactions.create(
            model=os.environ["GEMINI_MODEL"],
            input=history,
            tools=DECLARATIONS,
            system_instruction=f"Today is {date.today():%A, %d %B %Y}.",
            store=False,
        )

        calls = []
        for step in interaction.steps:
            history.append(step.model_dump())
            if step.type == "function_call":
                calls.append(step)

        # No tool requested, so this is the final answer
        if not calls:
            print("    history now has", len(history), "items")
            return interaction.output_text

        for call in calls:
            print("using tool:", call.name, call.arguments)
            result = FUNCTIONS[call.name](**call.arguments)
            # Standard format: Gemini's function_result step
            history.append(
                {
                    "type": "function_result",
                    "name": call.name,
                    "call_id": call.id,
                    "result": [{"type": "text", "text": result}],
                }
            )

    return "I stopped after too many steps."


while True:
    request = input("You: ")
    if request == "quit":
        break
    print("Assistant:", handle(request))
