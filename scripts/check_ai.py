"""Quick check that the API key and model work. Uses one request of your daily limit."""

import os

from google import genai

client = genai.Client()

interaction = client.interactions.create(
    model=os.environ["GEMINI_MODEL"],
    input="Explain what an AI agent is in two lines",
)

print(interaction.output_text)
