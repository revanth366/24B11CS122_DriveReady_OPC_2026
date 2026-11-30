# Day 5 – Memory and RAG

**Project:** Sweet Crumbs Home Bakery  
**Environment:** Google Colab  
**Goal:** Complete the single agent by adding conversation memory and a searchable FAQ knowledge base.

## What this build covers

1. Three kinds of memory: conversation, customer, and knowledge.
2. Conversation memory using LangGraph `InMemorySaver` and a separate `thread_id` for each customer conversation.
3. Embeddings and semantic search through ChromaDB.
4. FAQ/policy retrieval using a `search_faq` tool.
5. A single agent combining the Day 4 tools, memory, and RAG.
6. Grounding tests, separate-customer tests, and Day 5 test cases.

## Files

- `day5.py` – Colab code, arranged into numbered cells.
- `README.md` – Setup, execution steps, and submission checklist.

## Before running

1. Open your Day 4 Google Colab notebook.
2. Make sure your `GROQ_API_KEY` is saved in Colab Secrets.
3. Keep your Day 4 tools (`get_price`, `is_open`, and `log_order`) if you already implemented them. The Day 5 script includes simple in-memory versions so it can also be run as a standalone exercise.
4. Upload `day5.py` to Colab, or copy its numbered sections into notebook cells.
5. Run the cells from top to bottom. Run the `!pip install` cell first.

## Run in Google Colab

1. Open https://colab.research.google.com/
2. Create a notebook named `Day5_Sweet_Crumbs.ipynb`.
3. Upload `day5.py` using the Files panel, or copy each `CELL` section into a separate notebook cell.
4. Run each cell in order.
5. Check that the FAQ count is 12 and that the semantic-search preview returns delivery-related information.
6. Test the `ravi` and `sravani` threads. Ravi's follow-up should use Ravi's earlier messages, without mixing Sravani's conversation.
7. Test policy questions and an unsupported question such as “Do you sell biryani?”
8. Run your existing Day 3 test runner if it is available, and record the pass rate. The tutorial target is at least 80%.

## Important notes

- The policies in `FAQS` are fictional training data from the Sweet Crumbs case study. Replace them with your own business's 15–20 verified facts for the independent part of the assignment.
- `InMemorySaver` stores conversation state only in the current runtime. Resetting Colab loses it.
- The default in-memory Chroma client is also temporary. Resetting Colab loses the collection.
- The Day 5 code is prepared for Colab and has not been run using your Groq key or Google account. Package/API versions can change; if an error appears, share the full traceback to debug it.
- The included `log_order` is an in-memory demonstration. If you already have the Google Sheets `log_order` tool from Day 4, reuse that implementation instead so orders continue to be written to your sheet.

## Your 30% – independent work

1. Load 15–20 facts about your own business into ChromaDB, one fact per document/chunk.
2. Create a `search_...` tool with a docstring describing the topics it searches.
3. Add the search tool to your Day 4 agent and add a checkpointer.
4. Test with two different `thread_id` values.
5. Ask a question that your knowledge base does not cover. The agent should say it will check rather than invent an answer.
6. Run all tests and record the pass rate. Aim for at least 80%.

## Suggested GitHub structure

```text
Roll_Number_DriveReady_OPC_2026/
└── Day-5/
    ├── day5.py
    └── README.md
```

After adding the files to your repository:

```bash
git add Day-5/
git commit -m "Complete Day 5 - Memory and RAG"
git push
```

