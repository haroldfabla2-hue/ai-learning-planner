from langgraph.graph import StateGraph, END
from typing import TypedDict
from nodes.ask_user_input import ask_user_input_node
from nodes.classify_profile import classify_profile_node
from nodes.generate_plan import generate_plan_node

# Updated state schema
class LearningState(TypedDict):
    goal: str
    experience: str
    user_profile: str
    learning_plan: str

def should_continue(state: LearningState) -> str:
    """Determine whether to restart or end based on user input."""
    # This will be called after generate_plan to ask if user wants to continue
    return "ask_again" if state.get("goal") else END

def ask_continue_node(state: LearningState) -> LearningState:
    """Ask user if they want to generate another plan."""
    response = input("\n🔄 Would you like to generate a new plan? (yes/no): ").strip().lower()
    if response in ["yes", "y"]:
        # Clear state for new session
        return {"goal": "", "experience": "", "user_profile": "", "learning_plan": ""}
    else:
        print("👋 Goodbye!")
        # Return empty goal to signal end
        return {"goal": None, "experience": "", "user_profile": "", "learning_plan": state.get("learning_plan", "")}

# Build the graph
builder = StateGraph(LearningState)
builder.add_node("ask_user_input", ask_user_input_node)
builder.add_node("classify_profile", classify_profile_node)
builder.add_node("generate_plan", generate_plan_node)
builder.add_node("ask_continue", ask_continue_node)

builder.set_entry_point("ask_user_input")
builder.add_edge("ask_user_input", "classify_profile")
builder.add_edge("classify_profile", "generate_plan")
builder.add_edge("generate_plan", "ask_continue")

# Conditional edge: if goal is None/empty string, end; otherwise restart
def route_after_continue(state: LearningState) -> str:
    if state.get("goal") is None or state.get("goal") == "":
        return "ask_user_input"
    return END

builder.add_conditional_edges(
    "ask_continue",
    route_after_continue,
    {
        "ask_user_input": "ask_user_input",
        END: END
    }
)

graph = builder.compile()

# Run
if __name__ == "__main__":
    while True:
        result = graph.invoke({})
        
        print("\n✅ Profile detected:")
        print(result["user_profile"])
        print("\n📘 Personalized learning plan:")
        print(result["learning_plan"])
        
        # Ask if user wants to continue
        response = input("\n🔄 Would you like to generate a new plan? (yes/no): ").strip().lower()
        if response not in ["yes", "y"]:
            print("👋 Goodbye!")
            break
