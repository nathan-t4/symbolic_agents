from symbolic_agents.model.models import GroqModel, Model
from symbolic_agents.model.tools import AgentTool, ToolCallResponse

def get_model(provider: str, model: str) -> Model:
    match provider:
        # case "openai":
        #     return OpenAIModel(model)
        # case "anthropic":
        #     return ClaudeModel(model)
        # case "google":
        #     return GeminiModel(model)
        case "groq":
            return GroqModel(model)
        case _:
            raise ValueError(f"{provider} not supported yet!")

__all__ = ['GroqModel', 'get_model', 'AgentTool']