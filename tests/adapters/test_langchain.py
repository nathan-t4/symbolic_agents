import pytest
from symbolic_agents.adapters.langchain.process import fromLangChain
from symbolic_agents.automaton.models import Edge, LabellingAgent, State, AP
from symbolic_agents.config import DEFAULT_LABELLING_AGENT_CONFIG
from symbolic_agents.examples.langchain.chatbot import construct_chatbot_graph

""" TODO: test langchain to LTS adapter on chatbot example """

def test_langchain_chatbot():
    graph = construct_chatbot_graph()
    lts = fromLangChain(graph)

    expected_aps = {
        'START': AP(name='START', description='start state'),
        'END': AP(name='END', description='end state'),
        'chatbot': AP(name='chatbot', description='chatbot state'),
    }
    expected_states = {
        'START': State('START', [expected_aps['START']]),
        'chatbot': State('chatbot', [expected_aps['chatbot']]),
        'END': State('END', [expected_aps['END']]),
    }
    expected_transitions = set([
        Edge(edges=(expected_states['START'], expected_states['chatbot'])),
        Edge(edges=(expected_states['chatbot'], expected_states['END'])),
    ])

    assert lts.aps == expected_aps
    assert lts.states == expected_states
    assert lts.transitions == expected_transitions

def test_langchain_chatbot_preprocess():
    from copy import deepcopy

    graph = construct_chatbot_graph()
    lts = fromLangChain(graph)

    print(repr(lts))

    model_config = DEFAULT_LABELLING_AGENT_CONFIG

    processed_lts = LabellingAgent(model_config).preprocess(deepcopy(lts))

    print(repr(processed_lts))

    delta_aps = set(processed_lts.aps.values()).difference(set(lts.aps.values()))


    assert len(delta_aps) > 1, "New atomic propositions should be added to the LTS"
    assert any(lts.states[k].aps != processed_lts.states[k].aps for k in lts.states.keys()), "New atomic propositions should be assigned to at least one state"

# TODO: test TL synthesis 

if __name__ == "__main__":
    test_langchain_chatbot_preprocess()