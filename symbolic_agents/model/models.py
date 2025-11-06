import os 
import json
from abc import ABC, abstractmethod

from openai import OpenAI
from anthropic import Anthropic
from google import genai
from groq import Groq

from dotenv import load_dotenv
from typing import List, Dict
from pydantic import BaseModel

from symbolic_agents.model.tools import AgentTool, ToolCallResponse, ToolCallOutput

load_dotenv()


class Model(ABC):
    def __init__(self, model):
        self.model = model
    
    @abstractmethod
    def response(self, input, **kwargs):
        pass

    @abstractmethod
    def tool_call(self, input, tools: Dict[str, AgentTool], **kwargs):
        pass

class GroqModel(Model):
    def __init__(self, model):
        supported_models = ['groq/compound', 'meta-llama/llama-4-scout-17b-16e-instruct', 'openai/gpt-oss-20b'] # gpt-oss-20b is not reliable for tool calls
        if model not in supported_models:
            raise ValueError(f"Model {model} not supported for Groq. Supported models: {supported_models}")
        
        super(GroqModel, self).__init__(model)
        assert os.getenv('GROQ_API_KEY') is not None, "GROQ_API_KEY environment variable not set"
        self.client = Groq(api_key=os.getenv('GROQ_API_KEY'))
    
    def _response_with_messages(self, messages: List[Dict[str, str]], output_model: BaseModel | None = None, **kwargs):
        response_format = None
        if output_model:
            response_format = {
                "type": "json_schema",
                "json_schema": {
                    "name": output_model.__name__.lower(),
                    "schema": output_model.model_json_schema(),
                    "additionalProperties": False
                }
            }
        
        output = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            response_format=response_format,
            **kwargs
        )

        if output_model:
            json_content = output.choices[0].message.content or "{}"
            parsed_data = json.loads(json_content)
            try:
                return output_model(**parsed_data)
            except Exception as e:
                # TODO: more robust error handling
                # print("Error parsing JSON to Schema ", e)
                return output.choices[0].message.content

        else:
            return output.choices[0].message.content
    
    def response(self, input, output_model: BaseModel | None = None, tools: List[AgentTool] = None, **kwargs):
        if tools:
            # This starts a new context window after the tool call...
            tool_output = self.tool_call(input, tools, **kwargs)
            # print(tool_output)
            if tool_output.tool_name is None:
                messages = [
                    {
                        "role": "user",
                        "content": input
                    }
                ]
                return self._response_with_messages(messages, output_model)
            else:
                messages = [
                    {
                        "role": "system",
                        "content": f"You called the following tool to help respond to the user's question: {tool_output}",
                    },
                    {
                        "role": "user",
                        "content": input
                    }
                ]

                return self._response_with_messages(messages, output_model)

        else:
            messages = [
                {
                    "role": "user",
                    "content": input
                }
            ]
            return self._response_with_messages(messages, output_model, **kwargs)
        
    
    def tool_call(self, input, tools: Dict[str, AgentTool], **kwargs):
        # TODO: logger.warning("Tool calling is not reliable for openai/gpt-oss-20b models")
        messages = [
            {
                "role": "system",
                "content": f"You are an assistant that can use tools. You have access to the following tool: {'\n'.join([str(tool) for tool in tools.values()])}. You are encouraged to call a tool to help respond to the user's question, but you are not required to do so. If you do not call a tool, return tool_name: None and tool_parameters: None. You must return a JSON object with the tool name and tool parameters."
            },
            {
                "role": "user",
                "content": input,
            }
        ]

        tool_call: ToolCallResponse = self._response_with_messages(messages, output_model=ToolCallResponse)

        print("Tool call: ", tool_call)
        print("Tools: ", tools)

        if tool_call.tool_name is None:
            return ToolCallOutput(tool_name=None, tool_output=input)

        tool = tools[tool_call.tool_name]
        if tool_call.tool_parameters:
            tool_parameters = json.loads(tool_call.tool_parameters)
            tool_output = tool.tool_call(**tool_parameters)
        else:
            tool_output = tool.tool_call()

        return ToolCallOutput(tool_name=tool_call.tool_name, tool_output=str(tool_output))
    
    def judge(self, agent_output, expected_output, metric):
        class Judgement(BaseModel):
            judgement: bool

        messages = [
            {
                "role": "system",
                "content": f"You are a judge that determines if the agent's output conveys the same information as the expected output.  Return 1 if the agent's output has the same meaning as the expected output, 0 otherwise."
            },
            {
                "role": "user",
                "content": f"Agent output: {agent_output}\nExpected output: {expected_output}"
            }
        ]
        output = self._response_with_messages(messages, output_model=Judgement)

        return bool(output.judgement)

# class OpenAIModel(Model):
#     def __init__(self, model):
#         supported_models = ['gpt-5-nano']
#         if model not in supported_models:
#             raise ValueError(f"Model {model} not supported for OpenAI. Supported models: {supported_models}")
        
#         super(OpenAIModel, self).__init__(model)
#         assert os.getenv('OPENAI_API_KEY') is not None, "OPENAI_API_KEY environment variable not set"
#         self.client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
    
#     def response(self, input, output_model: BaseModel | None = None, **kwargs):
#         output = self.client.responses.create(
#             self.model, 
#             input=input, 
#             text_format=output_model,
#             **kwargs
#             )

#         if output_model:
#             return output_model(**json.loads(output.output_text))
#         else:
#             return output.output_text

# class ClaudeModel(Model):
#     def __init__(self, model):
#         super(ClaudeModel, self).__init__(model)
#         self.client = Anthropic()
    
#     def response(self, input, **kwargs):
#         return self.client.messages.create(self.model, input, **kwargs)

# class GeminiModel(Model):
#     def __init__(self, model):
#         super(GeminiModel, self).__init__(model)
#         assert os.getenv('GEMINI_API_KEY') is not None, "GEMINI_API_KEY environment variable not set"
#         self.client = genai.Client(apikey=os.getenv('GEMINI_API_KEY'))
    
#     def response(self, input, **kwargs):
#         pass