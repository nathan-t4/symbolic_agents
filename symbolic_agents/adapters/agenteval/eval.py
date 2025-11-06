"""
    Read tests and model config yaml file
    wrap in common AgentEval wrapper, which uses the "model config" model to run the tests

    agenteval init -- generates agenteval.yml

    agenteval run
"""

import os
import yaml

from symbolic_agents.eval.models import AgentEval, EvalConfig, EvalStats
from symbolic_agents.automaton.models import LTS

class AmazonEval(AgentEval):

    def __init__(self, lts: LTS, config: EvalConfig):
        super(AmazonEval, self).__init__(lts, config)

    def evaluate(self, test_path) -> EvalStats:        
        os.system(f'agenteval run {test_path}')

        summary_path = os.path.join(self.home_dir, "agenteval_summary.md")
        traces_dir = os.path.join(self.home_dir, "agenteval_traces")

        # TODO: assign lts.aps to traces and return traces

        stats = EvalStats(traces)

        return stats