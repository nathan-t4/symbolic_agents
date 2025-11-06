from dataclasses import dataclass

@dataclass
class VerifierConfig:
    process: str

@dataclass
class LabellingAgentConfig:
    model: str
    provider: str

DEFAULT_LABELLING_AGENT_CONFIG = LabellingAgentConfig(model="openai/gpt-oss-20b", provider="groq")