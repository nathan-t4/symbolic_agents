import pytest
from pydantic import BaseModel

from symbolic_agents.model import get_model, Model, AgentTool

def test_groq():
    model = get_model("groq", "groq/compound")
    assert isinstance(model, Model)

def test_groq_structured_response():
    model = get_model("groq", "meta-llama/llama-4-scout-17b-16e-instruct")
    assert isinstance(model, Model)

    class User(BaseModel):
        name: str
        age: int
    
    output = model.response(
        input="Extract: Jason is 25 years old",
        output_model=User,
    )

    assert output == User(name="Jason", age=25)

def test_groq_tool_call_with_unstructured_response():
    model = get_model("groq", "meta-llama/llama-4-scout-17b-16e-instruct")
    assert isinstance(model, Model)
    
    def get_name():
        return "Jason"
    
    tools = {"get_name": AgentTool(name="get_name", description="Get user name", input_schema=None, output_schema=None, tool_call=get_name)}
    
    output = model.response(
        input="What is the user's name?",
        tools=tools,
    )

    print(output)

    assert "Jason" in output

def test_groq_tool_call_with_structured_response():
    model = get_model("groq", "meta-llama/llama-4-scout-17b-16e-instruct")
    assert isinstance(model, Model)

    class User(BaseModel):
        name: str
    
    def get_name():
        return "Jason"
    
    tools = {"get_name": AgentTool(name="get_name", description="Get user's name", input_schema=None, output_schema=User, tool_call=get_name)}
    
    output = model.response(
        input="What is the user's name?",
        output_model=User,
        tools=tools,
    )

    assert output == User(name="Jason")