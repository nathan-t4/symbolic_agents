from typing import Callable, Dict, Tuple, List
from pydantic import BaseModel
from dataclasses import dataclass, field
from symbolic_agents.config import LabellingAgentConfig, DEFAULT_LABELLING_AGENT_CONFIG
from symbolic_agents.model import get_model, Model, AgentTool
from symbolic_agents.automaton.logic import AP, TemporalLogicFormula, TemporalLogicFormulaDatabase

@dataclass
class State:
    name: str
    aps: set[AP, ...] = field(default_factory=set)
    allowed_tools: Dict[str, AgentTool] | None = None
    input_schema: BaseModel | None = None
    output_schema: BaseModel | None = None
    context: Dict = field(default_factory=dict)

    def __hash__(self):
        return hash((self.name, self.aps, self.allowed_tools, self.input_schema, self.output_schema, self.context))

@dataclass
class Edge:
    edges: Tuple[State, State]
    condition: Callable[[Dict], bool] = lambda ctx: True

    def __init__(self, edges: Tuple[State, State], condition: Callable = lambda ctx: True):
        self.edges = edges
        self.condition = condition

        assert edges[0].output_schema == edges[1].input_schema, "Input and output schemas must match"

    def __hash__(self):
        return hash((self.edges[0].name, self.edges[1].name, self.condition))
    
@dataclass
class Globals:
    description: str = ""
    context: Dict = field(default_factory=dict)

class LTS:
    """ Labelled Transition System with labelling and constraint synthesis AI agent """

    def __init__(
            self, 
            aps: Dict[str, AP] = {}, 
            states: Dict[str, State] = {}, # Or should be list?
            transitions: set[Edge] = set(), 
            globals: Globals = Globals(), 
            model_config: LabellingAgentConfig = DEFAULT_LABELLING_AGENT_CONFIG
        ):
        self.states = states
        self.transitions = set(transitions)
        self.aps = aps
        self.globals = globals
        self.model_config = model_config

        if model_config:
            self.labelling_agent = LabellingAgent(model_config)

    def __deepcopy__(self, memo):
        from copy import deepcopy
        copied = LTS(
            aps=deepcopy(self.aps, memo),
            states=deepcopy(self.states, memo),
            transitions=deepcopy(self.transitions, memo),
            globals=deepcopy(self.globals, memo),
            model_config=self.model_config,
        )
        return copied
    
    def set_labelling_agent(self, agent_config: LabellingAgentConfig):
        self.labelling_agent = LabellingAgent(agent_config)
    
    def synthesize_labelling(self):
        assert self.labelling_agent, "Labelling agent not set"

        # TODO: added because labelling agent fails sometimes
        for _ in range(2):
            try:
                self = self.labelling_agent.preprocess(self)
                break
            except Exception as e:
                print(f"Error synthesizing labelling: {e}")
                continue
    
    def add_state(self, state: State):
        self.states[state.name] = state

    def add_edge(self, edge: Edge):
        self.transitions.add(edge)
    
    def compile(self, model: Model):
        return CompiledLTS(self, model)
    
    def __repr__(self):
        """ This will be used to the LLM prompt """

        lines = []
        lines.append("Labelled Transition System:")
        lines.append("=" * 50)
        
        # Show states as nodes
        lines.append("States:")
        max_state_len = max(len(state.name) for state in self.states.values()) if self.states else 0

        for state in self.states.values():
            padded_state = state.name.ljust(max_state_len)
            lines.append(f"  {padded_state}")
            if state.aps:
                lines.append(f"    APs: {[ap.name for ap in state.aps]}")
            if state.allowed_tools:
                lines.append(f"    Allowed Tools: {[tool.name for tool in state.allowed_tools.values()]}")

        lines.append("\nTransitions:")
        max_transition_state_len = max(len(transition.edges[0].name) for transition in self.transitions) if self.transitions else 0

        for transition in self.transitions:
            from_state = transition.edges[0].name
            to_state = transition.edges[1].name
            padded_from_state = from_state.ljust(max_transition_state_len)
            lines.append(f"  {padded_from_state} --> {to_state}")
        
        if self.aps:
            lines.append("\nAtomic Propositions:")
            for ap in self.aps.values():
                lines.append(f"  {ap.name}: {ap.description}")
        
        if self.globals:
            lines.append("\nGlobals:")
            lines.append(f"  Description: {self.globals.description}")
            lines.append(f"  Context: {self.globals.context}")
        
        return "\n".join(lines)

class CompiledLTS:
    def __init__(self, lts: LTS, model: Model):
        self.lts = lts
        self._set_current_state(self.lts.states["START"])
        self.model = model
        self.transition_map = {s.name : [e for e in self.lts.transitions if e.edges[0].name == s.name] for s in self.lts.states.values()}

    def __repr__(self):
        return self.lts.__repr__()
    
    def reply(self, input: str) -> str:
        if self.current_state.name == "END":
            return "The agent has completed its task!"
        
        for transition in self.transition_map[self.current_state.name]:
            # TODO: what if condition for multiple transitions are met simultaneously?

            if transition.condition(self.current_state.context):
                self._set_current_state(transition.edges[1])
                break

        if self.current_state.allowed_tools:
            return self.model.response(input=input, tools=self.current_state.allowed_tools, output_model=self.current_state.output_schema)
        else:
            return self.model.response(input=input, output_model=self.current_state.output_schema)

    def get_state(self) -> State:
        return self.current_state
    
    def _set_current_state(self, state: State):
        self.current_state = state

########################################################

class LabelOutput(BaseModel):
    state_name: str
    new_aps: List[AP]

class LabelOutputList(BaseModel):
    outputs: List[LabelOutput]

class AtomsSynthesisOutput(BaseModel):
    new_aps: List[AP]

class LabellingAgent:
    def __init__(self, model_config: LabellingAgentConfig):
        self.model: Model = get_model(model_config.provider, model_config.model)
        self.model_config = model_config
    
    def preprocess(self, lts: LTS) -> LTS:
        """ Preprocess the LTS """
        new_aps = self._synthesize_aps(lts)
        lts.aps.update({ap.name : ap for ap in new_aps})

        processed_lts = self._label(lts, new_aps)
        # lts.constraints = self._synthesize_constraints(lts)
        return processed_lts

    def _label(self, lts: LTS, new_aps: List[AP]) -> LTS:
        """ Assign new aps to LTS """
        output = self.model.response(
            input=f"Given the list of new atomic propositions (AP) {new_aps}, assign the appropriate atomic propositions to each state of the following labelled transition system: {lts}",
            output_model=LabelOutputList,
        )

        # print("labelling output", "\n".join([f"  {label_output.state_name}: {label_output.new_aps}" for label_output in output.outputs]))

        for label_output in output.outputs:
            if label_output.state_name in lts.states:
                state = lts.states[label_output.state_name]
                state.aps = set(state.aps).union(label_output.new_aps)
        
        return lts

    
    def _synthesize_aps(self, lts: LTS) -> List[AP]:
        """ 
            Given an LTS of an agent, returns task-relevant atomic propositions.
        """
        input_prompt = f"""
            Given a labelled transition system:
            {lts}

            for the task {lts.globals.description} with atomic propositions {lts.aps}, please return a list of additional task relevant atomic propositions of the form AP(name, description). Make sure each atomic proposition is unique and not already in the list.
        """

        inferred_aps = self.model.response(input_prompt, output_model=AtomsSynthesisOutput)
        return inferred_aps.new_aps

    def _synthesize_constraints(self, lts: LTS) -> TemporalLogicFormulaDatabase:
        """ 
            TODO: Not tested yet. What schema should the TL formulas be?

            Given an LTS of an agent, returns task-relevant temporal logic formulas.
            This paper gives some constant LTs almost every task should have: https://arxiv.org/pdf/2510.14133 
        """
        input_prompt = f"""
            Given a labelled transition system:

            {lts}

            for the task {lts.globals.description} with atomic propositions {lts.aps}, please return all relevant temporal logic constraints for this task.

            Translate the following natural language sentences into an LTL formula and explain your
            translation step by step. Remember that X means "next", U means "until", G means
            "globally", F means "finally", which means GF means "infinitely often". The formula
            should only contain atomic propositions or operators &, ~, ->, <->, X, U, G, F.
        """

        inferred_rules = self.model.response(input_prompt, output_model=TemporalLogicFormula)

        return inferred_rules