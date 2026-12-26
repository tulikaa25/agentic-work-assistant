# Development guide (made-up sample)

## Local setup

Install uv, then run `uv sync` to create the virtual environment and install the dependencies. Copy `.env.example` to `.env` and fill in the values. Start the server with `uv run --env-file .env main.py`.

## Contribution process

Work on a separate branch for each change and keep the branch small.
Write a commit message that says what changed and why.
Before opening a pull request, run all the tests locally and make sure they pass.
Describe how you checked the change in the pull request description, including anything you could not test.
Ask one teammate to review it. The reviewer checks behaviour first, then readability, then style.
Reply to every review comment, either with a change or with the reason for not changing it.
Merge only after approval and a green build. Delete the branch after merging.
If a change breaks the main branch, revert it first and investigate afterwards, so that others are not blocked while you look for the cause.
