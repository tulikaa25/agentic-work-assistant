import os

from google import genai

client = genai.Client()
history = []


def handle(request):
    #adding the user input to history and passing entire history as input
    history.append({"type": "user_input", "content": [{"type": "text", "text": request}]})

    interaction = client.interactions.create(
        model=os.environ["GEMINI_MODEL"],
        input=history,
        store=False,
    )

    for step in interaction.steps:
        history.append(step.model_dump())

    print("    history now has", len(history), "items")
    return interaction.output_text


while True:
    request = input("You: ")
    if request == "quit":
        break
    print("Assistant:", handle(request))
