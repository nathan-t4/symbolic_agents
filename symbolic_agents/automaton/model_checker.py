"""
    Given specification and graph and tests -> checks if process (graph) satisfies specification

    use PRISM? or NuSMV? to check if automaton (graph) meets specification

    Feedback to improve graph -> give failure cases back to LLM to modify graph

    https://github.com/yunhaoyang234

    test / eval - driven development --> failure on eval = automaton counterexample

    Automaton -> (return failure trace or none?)
"""

from trace import Trace
from typing import List
from automaton.models import LTS, TemporalLogicFormula
from eval.models import AgentEval


def model_check():
    ### download spot binaries? or conda? 
    pass

def verify_on_eval(lts: LTS, constraints, evaluation):
    """
    Evaluate a bounded temporal logic formula on a finite trace.

    formula: tuple defining the formula structure.
             Examples:
               ('P', 'goal')                     # atomic proposition
               ('F', 5, ('P', 'goal'))           # eventually goal within 5 steps
               ('G', 10, ('NOT', ('P','error'))) # always no error for 10 steps
               ('U', 8, ('P','safe'), ('P','goal')) # safe until goal within 8
    trace: list of states
    labels: dict mapping state -> set/list of atomic propositions true in that state

    TODO: take a look at pylogic
    """
    trace = evaluation.trace
    labels = lts.aps
    formula = constraints[0] # check all constraints later

    n = len(trace)

    def holds_at(phi, pos):
        op = phi[0]
        if op == 'P':
            prop = phi[1]
            if pos >= n:
                return False
            s = trace[pos]
            return prop in labels.get(s, set())
        if op == 'NOT':
            return not holds_at(phi[1], pos)
        if op == 'AND':
            return holds_at(phi[1], pos) and holds_at(phi[2], pos)
        if op == 'OR':
            return holds_at(phi[1], pos) or holds_at(phi[2], pos)
        if op == 'X':  # next
            return holds_at(phi[1], pos+1)
        if op == 'F':  # eventually within k steps
            k = phi[1]; sub = phi[2]
            for t in range(pos, pos+k+1):
                if t < n and holds_at(sub, t):
                    return True
            return False
        if op == 'G':  # globally for k steps
            k = phi[1]; sub = phi[2]
            for t in range(pos, pos+k+1):
                if not (t < n and holds_at(sub, t)):
                    return False
            return True
        if op == 'U':  # until within k
            k = phi[1]; phi1 = phi[2]; phi2 = phi[3]
            for t in range(pos, pos+k+1):
                if t < n and holds_at(phi2, t):
                    if all(holds_at(phi1, u) for u in range(pos, t)):
                        return True
            return False
        raise ValueError("Unknown operator: " + repr(op))

    return holds_at(formula, 0)

def verify(lts: LTS, constraints: List[TemporalLogicFormula], evaluations: AgentEval):
    """ 
        Verifies whether LTS satisfies specs on evals 
    """
    counterexamples: List[Trace] = []

    for trace in evaluations.trace:
        valid = verify_on_eval(lts, constraints, trace)
        if not valid:
            counterexamples.append(trace)
        
    return counterexamples

def refine(result, lts, constraints):
    """ 
        Optimize LTS parameters (e.g. state prompts) to satisfy constraints given result from verify 
        by either optimizing state prompts are adding guardrails

        TODO: coming in v0.2.0
    """
    pass

