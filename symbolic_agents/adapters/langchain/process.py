"""
    Adapter for langchain / langgraph workflows
    Takes langgraph process graph -> turns into automaton + specifications

    need two methods: fromLangChain and toLangChain for process / agent (what about agents?)
"""

from tkinter import N
from typing import Optional
from langgraph.graph import StateGraph, START, END
from symbolic_agents.automaton.models import LTS, State, Edge, Globals, AP

def fromLangChain(graph: StateGraph, description: Optional[str] = None, context: Optional[dict] = {}) -> LTS:
    """ Transform a LangGraph StateGraph into an LTS.
        Args:
            graph: LangGraph StateGraph
            name: Optional name for the LTS
            description: Optional description for the LTS
        Returns:
            LTS: The LTS representation of the LangGraph StateGraph
    """
    states = graph.nodes
    transitions: set = graph.edges

    n = len(states)
    aps = {
        'START': AP(name='START', description='start state'),
        'END': AP(name='END', description='end state'),
    }
    aps.update({k : AP(name=k, description=f'{k} state') for k in states.keys()})

    states_dict = {
        'START': State('START', [aps['START']]),
        **{k : State(k, [aps[k]]) for k,v in states.items()},
        'END': State('END', [aps['END']]),
    }

    def _get_state_name(state: str) -> str:
        if state == '__start__':
            return 'START'
        elif state == '__end__':
            return 'END'
        else:
            return state

    transitions = [Edge(edges=(states_dict[_get_state_name(e[0])], states_dict[_get_state_name(e[1])])) for e in transitions]

    globals = Globals(description=description, context=context)
 
    return LTS(aps=aps, states=states_dict, transitions=transitions, globals=globals)

def toLangChain(lts: LTS) -> StateGraph:
    pass