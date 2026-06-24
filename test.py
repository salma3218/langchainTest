# exemple_simple.py
from typing import TypedDict
from langgraph.graph import StateGraph, END

# ── 1. Le State ──────────────────────────────────────
class SimpleState(TypedDict):
    message: str      # message de l'utilisateur
    category: str     # "COMPLAINT" ou "GREETING"
    log: str          # log de la plainte si applicable
    response: str     # réponse finale

# ── 2. Les Nodes ─────────────────────────────────────
def classifier_node(state: SimpleState) -> SimpleState:
    msg = state["message"].lower()
    if any(word in msg for word in ["problème", "bug", "erreur"]):
        category = "COMPLAINT"
    else:
        category = "GREETING"
    return {**state, "category": category}

def complaint_node(state: SimpleState) -> SimpleState:
    log = f"[LOG] Plainte enregistrée : {state['message']}"
    return {**state, "log": log}

def greeting_node(state: SimpleState) -> SimpleState:
    return {**state, "log": ""}

def response_node(state: SimpleState) -> SimpleState:
    if state["category"] == "COMPLAINT":
        response = f"Nous avons enregistré votre problème. {state['log']}"
    else:
        response = "Bonjour ! Comment puis-je vous aider ?"
    return {**state, "response": response}

# ── 3. La fonction de routage conditionnel ───────────
def route(state: SimpleState) -> str:
    return state["category"].lower()

# ── 4. Assembler le Graph ────────────────────────────
graph = StateGraph(SimpleState)

graph.add_node("classifier", classifier_node)
graph.add_node("complaint",  complaint_node)
graph.add_node("greeting",   greeting_node)
graph.add_node("response",   response_node)

graph.set_entry_point("classifier")

graph.add_conditional_edges("classifier", route, {
    "complaint": "complaint",
    "greeting":  "greeting",
})

graph.add_edge("complaint", "response")
graph.add_edge("greeting",  "response")
graph.add_edge("response",  END)

agent = graph.compile()

# ── 5. Test ──────────────────────────────────────────
print("=== Test 1 ===")
result = agent.invoke({"message": "J'ai un problème avec mon compte"})
print("Catégorie :", result["category"])
print("Réponse   :", result["response"])

print("\n=== Test 2 ===")
result = agent.invoke({"message": "Bonjour !"})
print("Catégorie :", result["category"])
print("Réponse   :", result["response"])