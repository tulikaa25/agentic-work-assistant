import os

from google import genai

client = genai.Client()


def handle(request):
    interaction = client.interactions.create(
        model=os.environ["GEMINI_MODEL"],
        input=request,
    )
    return interaction.output_text


while True:
    request = input("You: ")
    if request == "quit":
        break
    print("Assistant:", handle(request))