# Day 4 - Tools, Structured Output and Google Sheets
# Sweet Crumbs Home Bakery | Run in Google Colab
# Add GROQ_API_KEY in Colab Secrets and enable Notebook access.

!pip -q install -U langchain langchain-groq gspread pydantic

import os
from typing import Literal
from google.colab import userdata, auth
from langchain_groq import ChatGroq
from langchain.tools import tool
from langchain.agents import create_agent
from pydantic import BaseModel, Field, ValidationError

# Connect to Groq
groq_key = userdata.get("GROQ_API_KEY")
if not groq_key:
    raise ValueError("Add GROQ_API_KEY to Colab Secrets and enable Notebook access.")
os.environ["GROQ_API_KEY"] = groq_key
llm = ChatGroq(model="openai/gpt-oss-20b", temperature=0.2, max_retries=3)

# Connect to Google Sheets; open the existing sheet or create it once.
auth.authenticate_user()
import gspread
from google.auth import default
creds, _ = default()
gc = gspread.authorize(creds)
SHEET_NAME = "Sweet Crumbs Orders"
try:
    sh = gc.open(SHEET_NAME)
except gspread.SpreadsheetNotFound:
    sh = gc.create(SHEET_NAME)
ws = sh.sheet1
headers = ["name", "item", "qty", "date", "eggless", "total"]
if not ws.get_all_values():
    ws.append_row(headers)
print("Orders sheet:", sh.url)

# Business data
MENU = {"plum cake": 500, "chocolate cake": 650, "cupcake": 80}
HOURS = {
    "monday": "9 am to 8 pm", "tuesday": "9 am to 8 pm",
    "wednesday": "9 am to 8 pm", "thursday": "9 am to 8 pm",
    "friday": "9 am to 8 pm", "saturday": "9 am to 8 pm",
    "sunday": "10 am to 6 pm"
}

# Pydantic order record
class Order(BaseModel):
    """A cake order collected from a customer's chat message."""
    name: str = Field(description="Customer's first name", min_length=1)
    item: Literal["plum cake", "chocolate cake", "cupcake"]
    qty: int = Field(description="Number of items", ge=1)
    date: str = Field(description="Pickup date as stated by customer", min_length=1)
    eggless: bool

# Tools
@tool
def get_price(item: str, qty: int = 1) -> str:
    """Get the total price in rupees for a menu item and quantity.
    Args:
        item: plum cake, chocolate cake, or cupcake
        qty: Number of items requested
    """
    key = item.lower().strip()
    if qty < 1:
        return "Quantity must be at least 1."
    price = MENU.get(key)
    if price is None:
        return f"'{item}' is not on the menu. Available items: {', '.join(MENU)}."
    return f"{qty} x {key} = Rs {price * qty}"

@tool
def is_open(day: str) -> str:
    """Check the bakery opening hours for a weekday, for example Sunday."""
    hours = HOURS.get(day.lower().strip())
    return f"Sweet Crumbs is open {hours} on {day.title()}." if hours else f"'{day}' is not a valid weekday."

@tool
def log_order(name: str, item: str, qty: int, date: str, eggless: bool) -> str:
    """Save a confirmed cake order to the Orders sheet.
    Use only after receiving the customer's name, item, quantity and pickup date.
    """
    try:
        order = Order(name=name.strip(), item=item.lower().strip(),
                      qty=qty, date=date.strip(), eggless=eggless)
    except (ValidationError, AttributeError) as exc:
        return f"Could not save the order: {exc}. Ask the customer to correct it."
    total = MENU[order.item] * order.qty
    ws.append_row([order.name, order.item, order.qty, order.date,
                   "yes" if order.eggless else "no", total])
    return f"Saved: {order.qty} x {order.item} for {order.name} on {order.date}, Rs {total}."

# Structured-output exercise: parse five messy messages into Order records.
order_extractor = llm.with_structured_output(Order)
messy_messages = [
    "Hi, Ravi here. Need 2 eggless chocolate cakes on 24 Dec.",
    "I'm Anu. One plum cake for 25 December, normal is fine.",
    "This is Kiran, keep 6 cupcakes for tomorrow, eggless please.",
    "Book 1 chocolate cake for Meena on Sunday, eggless.",
    "Name is Sita. I want 3 plum cakes for 28 Dec, not eggless."
]
print("\nSTRUCTURED OUTPUT TESTS")
for i, message in enumerate(messy_messages, 1):
    try:
        parsed = order_extractor.invoke(message)
        print(f"Test {i}: parsed -> {parsed.model_dump()}")
    except Exception as exc:
        print(f"Test {i}: REVIEW -> {exc}")

# Agent with tools
SYSTEM = """ROLE: You are the friendly order assistant for Sweet Crumbs Home Bakery.
FACTS: Orders need 24 hours' notice. All cakes have eggless versions.
MENU: Plum cake Rs 500, chocolate cake Rs 650, cupcake Rs 80.
HOURS: Monday to Saturday 9 am to 8 pm; Sunday 10 am to 6 pm.
RULES:
- Always use get_price for prices and is_open for opening hours; never guess.
- Before log_order, collect name, menu item, quantity and pickup date.
- If any required detail is missing, ask the customer; do not save an incomplete order.
- Do not accept items outside the menu or quantities below 1.
- Never promise a delivery time.
- After saving, read the order back with its total.
FORMAT: Under 60 words, friendly, English or Telugu matching the customer.
"""
agent = create_agent(model=llm, tools=[get_price, is_open, log_order],
                     system_prompt=SYSTEM)

history = []
def chat(user_text: str) -> str:
    """Send a customer message to the agent and retain conversation history."""
    global history
    try:
        result = agent.invoke({"messages": history + [{"role": "user", "content": user_text}]})
        history = result["messages"]
        last_message = history[-1]
        return getattr(last_message, "content", str(last_message))
    except Exception as exc:
        print("Agent error:", exc)
        return "Sorry, I'm a little busy. Please try again in a minute."

# Normal customer tests
print("\nCUSTOMER TESTS")
print("Agent:", chat("Are you open on Sunday? How much are 2 chocolate cakes?"))
print("Agent:", chat("I'm Ravi. Please book 2 eggless chocolate cakes for 24 Dec."))

# Negative tests from the tutorial
print("\nNEGATIVE TESTS")
print("Unsupported item:", get_price.invoke({"item": "donut", "qty": 1}))
print("Invalid quantity:", get_price.invoke({"item": "cupcake", "qty": 0}))
print("Agent:", chat("I need 2 chocolate cakes."))  # missing name/date; agent should ask
print("Agent:", chat("Please book 0 cupcakes for tomorrow. My name is Ravi."))

# Inspect the trace
print("\nAGENT TRACE")
for message in history:
    if hasattr(message, "pretty_print"):
        message.pretty_print()
    else:
        print(message)

# Verify saved rows
print("\nLATEST GOOGLE SHEET ROWS")
for row in ws.get_all_values()[-10:]:
    print(row)

print("\nDay 4 run finished. Verify the outputs and Google Sheet before submission.")
