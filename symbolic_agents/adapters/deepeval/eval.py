import deepeval
from deepeval.test_case import LLMTestCase
from deepeval.tracing import observe, trace_manager

import numpy as np
import json
from typing import List, Dict

from symbolic_agents.eval.models import AgentEval, EvalConfig, EvalMetric, EvalStats
from symbolic_agents.automaton.models import LTS

"""
ConversationalTestCase(turns=[Turn(role="user", content="Please recommend me a product to buy"), Turn(role="assistant", content="I recommend you buy Product 1")])
metric = ConversationalGEval(name="Professionalism", criteria="Determine if the agent is professional and helpful.")
"""


class DeepEval(AgentEval):

    def __init__(self, lts: LTS, config: EvalConfig):
        super(DeepEval, self).__init__(lts, config)
    
    @observe()
    def evaluate(self, test_path) -> EvalStats:
        """
            Use @observe and trace_manager.get_all_traces_dict() to get traces
        """
        test_cases = self._load_test_cases(test_path)
        test_cases = [LLMTestCase(input=i, expected_output=o) for i,o in test_cases]
        N = len(test_cases)
        
        result = deepeval.evaluate(
            metrics=self.metric,
            test_cases=test_cases
        )

        successes = [r.success for r in result.test_results]
        p = np.count_nonzero(successes) / N

        print(trace_manager.get_all_traces_dict())

        return EvalStats(
            p=p,
            metric=EvalMetric.LLMAsJudge,
            traces=trace_manager.get_all_traces_dict()
        )
    
    def _load_test_cases(self, test_path) -> List[Dict[str, str]]:
        with open(test_path, 'r') as f:
            return json.load(f)