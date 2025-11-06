from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import List, Dict

from symbolic_agents.automaton.models import CompiledLTS, State
from symbolic_agents.model import get_model

@dataclass
class TraceState:
    input: str
    output: str
    state: State
    metric_passed: bool

@dataclass
class Trace:
    traces: List[TraceState]

class EvalMetric(Enum):
    LLMAsJudge = 'llm'

@dataclass
class EvalStats:
    p: float
    metric: EvalMetric
    traces: List[Trace]

    def __bool__(self):
        return self.p == 1
    
    def __repr__(self):
        return f"EvalStats(p={self.p}, metric={self.metric}, traces={self.traces})"

@dataclass
class EvalConfig:
    model: str
    provider: str
    metric: EvalMetric

DEFAULT_EVAL_CONFIG = EvalConfig(model="openai/gpt-oss-20b", provider="groq", metric=EvalMetric.LLMAsJudge)

@dataclass
class EvalTask:
    input: str
    expected_output: str
    # expected_state: str
    expected_context: Dict = field(default_factory=dict)

@dataclass
class EvalConversationTask:
    messages: List[EvalTask]

@dataclass
class EvalResponse:
    response: str
    terminated: bool
    context: Dict

class AgentEval:
    def __init__(self, agent: CompiledLTS, config: EvalConfig = DEFAULT_EVAL_CONFIG):
        self.agent = agent
        self.config = config
        self.metric = config.metric
        self.client = get_model(config.provider, config.model)

    def evaluate(self, tasks: List[EvalConversationTask] | EvalConversationTask | List[EvalTask] | EvalTask) -> EvalStats:
        """ This method runs the evaluation benchmark while assigning atomic propositions """

        if not isinstance(tasks, list):
            tasks = [tasks]
        
        N = len(tasks)
        task_success_arr = []
        traces_arr = []

        if self.metric == EvalMetric.LLMAsJudge:
            for task in tasks:
                success = True
                trace = []

                if not isinstance(task, EvalConversationTask):
                    task = EvalConversationTask(messages=[task])
                
                # self.agent._set_current_state(self.agent.lts.states[task.expected_state])
                for msg in task.messages:
                    agent_output = self.agent.reply(msg.input)
                    judge_outcome = self.client.judge(agent_output, msg.expected_output, self.metric)
                    trace.append(TraceState(msg.input, agent_output, self.agent.get_state(), judge_outcome))
                    success = success and judge_outcome
                
                task_success_arr.append(bool(success))
                traces_arr.append(trace)

        return EvalStats(p=sum(task_success_arr) / N, metric=self.metric, traces=traces_arr)        