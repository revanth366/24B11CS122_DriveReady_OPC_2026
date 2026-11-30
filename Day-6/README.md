# Day 6 – Workflows, Planning and LangGraph

**Project:** Sweet Crumbs Home Bakery  
**Environment:** Google Colab  
**Tutorial:** Day 6 – Level 3 Multi-agent  
**Goal:** Build a LangGraph workflow that routes each customer message to an FAQ agent, an order agent, or a general response.

## What the tutorial covers

1. Workflows vs agents.
2. Planning techniques: Chain-of-Thought, ReAct, and Plan-and-Execute.
3. A router using plain Python `if/else`.
4. LangGraph state using `TypedDict`.
5. Nodes and edges.
6. Conditional edges.
7. Visualizing and running the graph.
8. Two focused agents inside one workflow.

## Files

- `day6.py` – Colab code organized into numbered cells.
- `README.md` – Setup, execution, and submission checklist.

## Run in Google Colab

1. Open Google Colab: https://colab.research.google.com/
2. Create a notebook named `Day6_Sweet_Crumbs.ipynb`.
3. Upload `day6.py`, or copy each numbered `CELL` section into a separate notebook cell.
4. Make sure `GROQ_API_KEY` is saved in Colab Secrets. The script asks for the key if it is not found.
5. Run the cells in order, starting with package installation.
6. Check that the LangGraph diagram is displayed.
7. Run the sample messages and check the classified intent and response.
8. Test both English and Telugu-English customer messages.

## Workflow design

```text
START
  |
classify
  |
  +---- order ----> order_agent ----> END
  |
  +---- faq ------> faq_agent ------> END
  |
  +---- other ----------------------> END
```

### Components

- **State:** `BakeryState` carries `message`, `intent`, and `reply`.
- **Classifier:** Pydantic `Intent` returns one of `order`, `faq`, or `other`.
- **FAQ agent:** Has `search_faq`, `get_price`, and `is_open`.
- **Order agent:** Has `get_price` and `log_order`.
- **Nodes:** `classify`, `faq`, `order`, and `other`.
- **Conditional edge:** Routes from `classify` based on the detected intent.

The FAQ agent is not given `log_order`, so a question-handling path cannot accidentally save an order. Each agent receives only the tools needed for its job.

## Important notes

- This script recreates the basic Day 4/5 tools and FAQ collection so it can be run independently. If you want to continue your existing Day 5 notebook, reuse its existing `llm`, tools, and FAQ collection instead of defining them twice.
- The `log_order` implementation in this standalone file stores orders in a Python list. If you already have the Day 4 Google Sheets version, reuse that version for persistent order logging.
- The sample FAQ policies are fictional training facts for Sweet Crumbs Home Bakery.
- The code has not been executed with your Groq API key. LangChain and LangGraph APIs can change; share the full Colab traceback if a cell fails.
- A classifier can occasionally misclassify a message. Test your own messages and refine the `Intent` description if needed.

## Your 50% – independent work

1. Draw a workflow for one process in your own business before coding it.
2. Define a state using `TypedDict`.
3. Create a Pydantic intent classifier with suitable categories.
4. Create focused agents for the main tasks in your business.
5. Add nodes, normal edges, and conditional edges.
6. Compile and visualize the graph.
7. Test at least five messages, including English and Telugu-English if relevant.
8. Check that each agent has only the tools required for its role.

## Suggested GitHub structure

```text
Roll_Number_DriveReady_OPC_2026/
└── Day-6/
    ├── day6.py
    └── README.md
```

After adding the files to your repository:

```bash
git add Day-6/
git commit -m "Complete Day 6 - Workflows and LangGraph"
git push
```

## Submission checklist

- [ ] `day6.py` uploaded to GitHub
- [ ] `README.md` uploaded to GitHub
- [ ] Workflow diagram created
- [ ] Intent classifier tested
- [ ] FAQ, order, and other routes tested
- [ ] Graph compiled and visualized
- [ ] At least five messages tested
- [ ] Own business workflow drawn and implemented
