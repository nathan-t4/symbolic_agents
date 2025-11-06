from symbolic_agents.model import AgentTool
from symbolic_agents.examples.ecommerce_agent.models import ProductList, Product

def init_checkout():
    # send async request to checkout portal, wait for feedback.
    pass

def recommend_products() -> ProductList: # TODO: add parameter
    # perform RAG search on products, return list of products
    return ProductList(products=[Product(id="1", name="Product 1", price=100), Product(id="2", name="Product 2", price=200)])

def add_to_cart(product: Product):
    # add product to cart. Get cart from globals.
    pass

def submit_order():
    # submit order to backend
    pass

init_checkout_tool = AgentTool(
    name="init_checkout", 
    description="Initialize checkout", 
    input_schema=None, 
    output_schema=None, 
    tool_call=init_checkout
    )

recommend_products_tool = AgentTool(
    name="recommend_products", 
    description="Recommend products", 
    input_schema=None,
    output_schema=ProductList, 
    tool_call=recommend_products
)

add_to_cart_tool = AgentTool(
    name="add_to_cart", 
    description="Add product to cart", 
    input_schema=Product, 
    output_schema=None, 
    tool_call=add_to_cart
    )

submit_order_tool = AgentTool(
    name="submit_order", 
    description="Submit order", 
    input_schema=None, 
    output_schema=None, 
    tool_call=submit_order
)