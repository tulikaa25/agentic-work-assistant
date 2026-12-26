import json
import os

MAX_TURNS = 6  # summarise when there are more turns than this
KEEP_TURNS = 3  # turns that stay word for word

INSTRUCTION = (
    "You update the running summary of a conversation between a user and their work assistant. "
    "Write one new summary of a few short sentences that covers the previous summary and the new messages. "
    "Always keep names, exact dates, decisions, preferences and unfinished requests."
)


def compact(client, history, summary):
    """Move old turns out of history into the summary. Returns the summary."""
    # A turn starts at each user message, so a tool call is never split from its result
    starts = [i for i, item in enumerate(history) if item["type"] == "user_input"]
    if len(starts) <= MAX_TURNS:
        return summary

    cut = starts[-KEEP_TURNS]
    old = [item for item in history[:cut] if item["type"] != "thought"]
    text = f"Previous summary:\n{summary or 'none'}\n\nNew messages:\n{json.dumps(old, default=str)}"

    try:
        new_summary = client.interactions.create(
            model=os.environ["GEMINI_MODEL"],
            input=[{"type": "user_input", "content": [{"type": "text", "text": text}]}],
            system_instruction=INSTRUCTION,
            store=False,
        ).output_text
    except Exception as error:
        print("    could not summarise, keeping full history:", error)
        return summary

    if not new_summary:
        return summary

    del history[:cut]  # only after the summary exists, so nothing is lost on failure
    print("    summarised", len(starts) - KEEP_TURNS, "old turns")
    return new_summary
