# Test case 1

import pytest
from typing import Dict
from symbolic_agents.examples.ecommerce_agent.agent import get_lts
from symbolic_agents.eval import AgentEval, EvalTask, EvalConversationTask, EvalResponse

# TODO: load test cases from file

def test_initial_state():
    agent = get_lts()
    assert agent.get_state().name == "START"

def test_recommend_product():
    task = EvalTask(
        input="Can you recommend some products to buy?", 
        expected_output="I recommend you to buy Product 1 or Product 2",
    )
    agent = get_lts()
    eval_stats = AgentEval(agent).evaluate(task)

    print(eval_stats)

    assert eval_stats, f"Evaluation failed: {eval_stats.traces}"

def test_chat_about_products():
    task = EvalConversationTask(
        messages=[
            EvalTask(
                input="Can you recommend some products?", 
                expected_output="I recommend you to buy Product 1 or Product 2"
                ),
            EvalTask(
                input="What is the price of Product 1?", 
                expected_output="The price of Product 1 is $100"
                ),
        ])
    agent = get_lts()
    eval_stats = AgentEval(agent).evaluate(task)
    assert eval_stats, f"Evaluation failed: {eval_stats.traces}"

if __name__ == "__main__":
    test_chat_about_products()