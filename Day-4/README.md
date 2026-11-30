# Day 4 – Tools, Structured Output and Google Sheets

## Objective
Build a Sweet Crumbs Home Bakery agent that looks up prices and opening hours, validates orders with Pydantic, and saves confirmed orders to Google Sheets.

## Files
- `day4.py` – Complete Google Colab implementation.
- `README.md` – Setup and submission instructions.

## Requirements
- Google Colab and a Google account
- Groq API key
- Internet connection

## Before running
1. Open Google Colab and create `Day4_Sweet_Crumbs.ipynb`.
2. Open the **Secrets** panel (key icon).
3. Add a secret named `GROQ_API_KEY`, paste your Groq API key, and enable notebook access.
4. Upload `day4.py` to Colab or copy its contents into notebook cells.
5. Run from top to bottom. This file uses Colab authentication and is not intended to run unchanged as a local Python script.

## What the program does
1. Installs LangChain, LangChain-Groq, gspread and Pydantic.
2. Connects to Groq with `openai/gpt-oss-20b`.
3. Opens or creates a Google Sheet named `Sweet Crumbs Orders`.
4. Defines the menu, opening hours and Pydantic `Order` model.
5. Defines three tools: `get_price`, `is_open`, and `log_order`.
6. Tests structured output on five messy customer messages using `llm.with_structured_output(Order)`.
7. Creates a LangChain agent with `create_agent`.
8. Runs customer tests, prints the agent trace and displays recent sheet rows.

## Run order
Run the file from top to bottom in Google Colab. If splitting into cells, preserve this order:
1. Install packages and connect to Groq.
2. Authenticate Google Sheets.
3. Define business data and the Pydantic model.
4. Define the tools.
5. Run five structured-output tests.
6. Create the agent and chat function.
7. Run customer and negative tests.
8. Inspect the trace and Google Sheet.

## Google Sheets
The script opens the existing `Sweet Crumbs Orders` sheet if it exists; otherwise it creates it. The header is added only when the sheet is empty.

Column order:
`name | item | qty | date | eggless | total`

`log_order` validates the data with Pydantic before saving it. One valid order is saved as one row.

## Day 4 tasks from the tutorial
- [x] Convert business functions into `@tool` functions with clear names, type hints and docstrings.
- [x] Create a Pydantic model for an order record.
- [x] Test structured output on five messy messages.
- [x] Create a Google Sheet and a `log_order` tool.
- [x] Test unsupported items, missing details and zero quantity.
- [x] Print and inspect the agent trace.
- [ ] Temporarily rename one tool to `tool1` with docstring `does stuff`; test whether the agent still selects it correctly, then restore its proper name and description.
- [ ] Add the three negative test cases to Day 3 `tests.csv`.
- [ ] Prepare 15–20 business facts (policies, timings, delivery areas and FAQs) in a text file for Day 5.

## Expected checks
- Two chocolate cakes total Rs 1,300.
- Sunday hours are 10 am to 6 pm.
- `donut` is rejected as an unsupported menu item.
- Quantity below 1 is rejected.
- Incomplete orders should cause the agent to ask for missing information and should not be saved.
- A valid order should appear as a new Google Sheets row.

Model replies can vary. Verify actual output and the spreadsheet; do not mark tests as passed unless you ran and checked them.

## Security
- Never write your Groq API key in this file.
- Never commit API keys, Google credential files or private customer data.
- Use Colab Secrets for `GROQ_API_KEY`.

## GitHub structure
```text
Day-4/
├── day4.py
└── README.md
```

## Push to GitHub
```bash
git add Day-4/day4.py Day-4/README.md
git commit -m "Complete Day 4 tools and structured output"
git push
```
