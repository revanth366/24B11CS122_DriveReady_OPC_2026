# Day 5 - Memory and RAG: Sweet Crumbs Home Bakery
# Run this file in Google Colab, one cell/section at a time.
# It builds on the Day 4 tools and Groq setup.

# CELL 1 - Install packages
!pip -q install -U langchain langchain-groq langgraph chromadb

# CELL 2 - Imports and Groq model
import os
from getpass import getpass

from google.colab import userdata
from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain.agents import create_agent
from langgraph.checkpoint.memory import InMemorySaver
import chromadb

api_key = userdata.get("GROQ_API_KEY")
if not api_key:
    api_key = getpass("Enter your Groq API key: ")
os.environ["GROQ_API_KEY"] = api_key

llm = ChatGroq(
    model="openai/gpt-oss-20b",
    temperature=0.2,
)

# CELL 3 - Day 4 tools
# If you already have these tools in your Day 4 notebook, reuse those definitions.
MENU = {
    "plum cake": 500,
    "chocolate cake": 650,
    "cupcake": 80,
}
ORDERS = []

@tool
def get_price(item: str) -> str:
    """Return the listed price for a Sweet Crumbs menu item."""
    key = item.strip().lower()
    if key not in MENU:
        return f"{item} is not in our current menu."
    return f"{item.title()} costs Rs {MENU[key]}."

@tool
def is_open(day: str = "") -> str:
    """Return Sweet Crumbs opening hours."""
    return "Monday to Saturday: 9 AM to 8 PM. Sunday: 10 AM to 6 PM."

@tool
def log_order(name: str, item: str, quantity: int, pickup_date: str) -> str:
    """Record an order after confirming customer name, item, quantity and pickup date."""
    if quantity <= 0:
        return "Quantity must be greater than zero. Please confirm the quantity."
    if item.strip().lower() not in MENU:
        return f"{item} is not in our menu. Please choose a listed item."
    order = {
        "name": name,
        "item": item,
        "quantity": quantity,
        "pickup_date": pickup_date,
    }
    ORDERS.append(order)
    return f"Order recorded: {quantity} {item}(s) for {name}, pickup {pickup_date}."

# CELL 4 - Load the bakery FAQ/policy knowledge into ChromaDB
# These are fictional training policies for the Sweet Crumbs case study.
FAQS = {
    "delivery": "We deliver within 5 km of the bakery. Delivery is Rs 50, free for orders above Rs 1,000.",
    "payment": "We accept UPI and cash. Orders above Rs 1,000 need a 50% advance by UPI.",
    "cancellation": "Cancellation is free up to 12 hours before pickup. After that, the advance is not refunded.",
    "photo_cake": "Photo cakes and custom designs need 48 hours' notice.",
    "notice": "Regular orders need 24 hours' notice.",
    "eggless": "All our cakes have eggless versions at the same price.",
    "allergens": "Plum cake contains nuts and dried fruit. Cupcakes and chocolate cake are nut-free.",
    "storage": "Keep cakes in the fridge and eat them within 3 days.",
    "message": "A message on the cake is free, up to 20 letters.",
    "candles": "Candles are free with every cake.",
    "discounts": "Bulk-order discounts need the owner's approval.",
    "pickup": "Pickup is during opening hours: Monday to Saturday 9 am to 8 pm, Sunday 10 am to 6 pm.",
}

# A fresh in-memory Chroma client is enough for this Colab exercise.
chroma_client = chromadb.Client()
faq_collection = chroma_client.get_or_create_collection(name="sweet_crumbs_faq")
faq_collection.upsert(
    ids=list(FAQS.keys()),
    documents=list(FAQS.values()),
)
print("FAQ facts stored:", faq_collection.count())

# CELL 5 - Try a semantic search before making it an agent tool
preview = faq_collection.query(
    query_texts=["Can you send the cake to my house?"],
    n_results=2,
)
print("Search preview:")
for document in preview["documents"][0]:
    print("-", document)

# CELL 6 - Create the search_faq tool
@tool
def search_faq(question: str) -> str:
    """Search Sweet Crumbs policies and FAQs about delivery, payment, cancellation,
    photo cakes, notice, eggless cakes, allergens, storage, messages, candles,
    discounts and pickup. Use for policy questions, not prices or opening hours."""
    results = faq_collection.query(
        query_texts=[question],
        n_results=3,
    )
    documents = results.get("documents", [[]])[0]
    if not documents:
        return "NO_RELEVANT_POLICY_FOUND"
    return "\n".join(documents)

# Test the tool directly
print(search_faq.invoke({"question": "Can I pay using UPI?"}))
print(search_faq.invoke({"question": "Do you sell biryani?"}))

# CELL 7 - Build the complete single agent with conversation memory
SYSTEM = """ROLE: You are the friendly assistant for Sweet Crumbs Home Bakery.

RULES:
- Use get_price for menu prices and is_open for opening hours. Never guess them.
- For policy questions, use search_faq and answer only from the information it returns.
- If the search result does not contain the answer, say: "I'll check with the owner."
- Use log_order only after confirming customer name, item, quantity and pickup date.
- Ask a follow-up question when required order details are missing.
- Do not mix information between customers or invent policies.

FORMAT:
- Keep replies under 60 words.
- Be friendly.
- Reply in English or Telugu, matching the customer's language.
"""

memory = InMemorySaver()
agent = create_agent(
    model=llm,
    tools=[get_price, is_open, log_order, search_faq],
    system_prompt=SYSTEM,
    checkpointer=memory,
)

def chat(thread_id: str, message: str) -> str:
    """Send one message to the agent while retaining this thread's conversation."""
    config = {"configurable": {"thread_id": thread_id}}
    try:
        result = agent.invoke(
            {"messages": [{"role": "user", "content": message}]},
            config=config,
        )
        return result["messages"][-1].content
    except Exception as error:
        print("Agent error:", repr(error))
        return "Sorry, I'm a little busy. Please try again in a minute."

# CELL 8 - Test two separate customer threads
print("RAVI - message 1")
print(chat("ravi", "Hi, I'm Ravi. Do you deliver? My order is about Rs 1,300."))

print("\nSRAVANI - separate customer")
print(chat("sravani", "Hello! Can I pay by UPI?"))

print("\nRAVI - follow-up in the same thread")
print(chat("ravi", "Does the plum cake have nuts?"))

print("\nRAVI - test conversation memory")
print(chat("ravi", "What's my name, and will I pay for delivery?"))

# CELL 9 - Negative and grounding tests
test_questions = [
    "How much notice do photo cakes need?",
    "Is chocolate cake nut-free?",
    "Can I cancel 2 hours before pickup?",
    "Do you sell biryani?",
]
for question in test_questions:
    print("\nCustomer:", question)
    print("Agent:", chat("test-" + str(test_questions.index(question)), question))

# CELL 10 - Inspect what the agent did
# The final state includes the messages and tool calls for this thread.
state = agent.get_state({"configurable": {"thread_id": "ravi"}})
print("Ravi thread message count:", len(state.values.get("messages", [])))
for message in state.values.get("messages", []):
    print(type(message).__name__, ":", str(getattr(message, "content", ""))[:300])

# CELL 11 - Add Day 5 questions to the Day 3 test CSV
# If tests.csv is already in the Colab working directory, this appends the new cases.
from pathlib import Path

new_test_rows = [
    "Do you deliver?,5 km",
    "Is the plum cake nut-free?,nuts",
    "How much notice for a photo cake?,48",
    "Can I pay by UPI?,UPI",
    "Do you sell biryani?,check with the owner",
]
tests_path = Path("tests.csv")
if tests_path.exists():
    with tests_path.open("a", encoding="utf-8") as file:
        file.write("\n" + "\n".join(new_test_rows) + "\n")
    print("Appended Day 5 cases to tests.csv")
else:
    tests_path.write_text(
        "question,expected\n" + "\n".join(new_test_rows) + "\n",
        encoding="utf-8",
    )
    print("Created tests.csv with Day 5 cases")

# CELL 12 - Sign-off checklist
print("""
DAY 5 CHECKLIST
[ ] Three memory types understood: conversation, customer, knowledge
[ ] Different thread_id values keep customers separate
[ ] Same thread_id remembers earlier messages
[ ] FAQ facts stored in ChromaDB
[ ] search_faq retrieves relevant policies
[ ] Unknown questions are not answered with invented policies
[ ] Day 3/4 tools still work: get_price, is_open, log_order
[ ] Day 5 test cases added and full tests run
[ ] Test pass rate recorded (target: at least 80%)

NOTE: InMemorySaver and the in-memory Chroma client are temporary.
Their contents are lost when the Colab runtime is reset.
""")
