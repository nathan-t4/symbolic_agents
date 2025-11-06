from symbolic_agents.adapters.agenteval.eval import AmazonEval
from symbolic_agents.adapters.deepeval.eval import DeepEval
from symbolic_agents.adapters.langchain.process import fromLangChain, toLangChain
from symbolic_agents.eval.models import AgentEval, EvalConfig
from symbolic_agents.automaton.models import LTS

def toLTS(provider: str, process):
    if provider == 'langchain':
        return fromLangChain(process)
    else:
        raise ValueError(f"Unsupported provider: {provider}")

def toProcess(provider: str, lts: LTS):
    if provider == 'langchain':
        return toLangChain(lts)
    else:
        raise ValueError(f"Unsupported provider: {provider}")

def get_eval(provider: str, lts: LTS, config: EvalConfig):
    if provider == 'agenteval':
        return AmazonEval(lts, config)
    elif provider == 'deepeval':
        return DeepEval(lts, config)
    else:
        raise ValueError(f"Unsupported provider: {provider}")