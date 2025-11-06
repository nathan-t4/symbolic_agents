from symbolic_agents.automaton.models import Globals, State, Edge, LTS
from symbolic_agents.model import get_model, Model
from symbolic_agents.examples.ecommerce_agent.tools import *
from symbolic_agents.examples.ecommerce_agent.models import Cart, Product

def get_lts():
    StartState = State(name="START", allowed_tools=None)
    ChatState = State(name="CHAT", allowed_tools={"recommend_products": recommend_products_tool, "add_to_cart": add_to_cart_tool})
    ReadyToCheckoutState = State(name="READY_TO_CHECKOUT", allowed_tools={"init_checkout": init_checkout_tool})
    SubmitOrderState = State(name="SUBMIT_ORDER", allowed_tools={"submit_order": submit_order_tool})
    EndState = State(name="END", allowed_tools=None)

    states = {
        "START": StartState,
        "CHAT": ChatState,
        "READY_TO_CHECKOUT": ReadyToCheckoutState,
        "SUBMIT_ORDER": SubmitOrderState,
        "END": EndState,
    }

    edges = [
        Edge(edges=(StartState, ChatState)),
        Edge(edges=(ChatState, ReadyToCheckoutState)),
        Edge(edges=(ReadyToCheckoutState, SubmitOrderState)),
        Edge(edges=(SubmitOrderState, EndState)),
    ]

    globals = Globals(description="E-commerce Support Agent", context={"cart": Cart(items=[])})

    lts = LTS(states=states, transitions=edges, globals=globals)
    lts.synthesize_labelling()

    agent = lts.compile(model=get_model("groq", "openai/gpt-oss-20b"))
    return agent

# Can either prompt model for LT constraints or synthesize them
# e.g. Must have items in cart before initiating checkout
# e.g. Must initiate checkout before submitting order

if __name__ == '__main__':
    get_lts()