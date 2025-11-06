from pydantic import BaseModel, Field
from typing import Callable

class AgentTool(BaseModel):
    name: str
    description: str
    input_schema: type | None = None
    output_schema: type | None = None
    tool_call: Callable = lambda input, **kwargs: input # TODO: support MCP

    def __call__(self, input, **kwargs):
        if self.input_schema:
            input = self.input_schema(**input)
        response = self.tool_call(input, **kwargs)
        if self.output_schema:
            return self.output_schema(**response)
        else:
            return response
    
    def __str__(self):
        return f"AgentTool(name={self.name}, description={self.description}, input_schema={self.input_schema}, output_schema={self.output_schema})"

class ToolCallResponse(BaseModel):
    tool_name: str = Field(description="The name of the tool to call.")
    tool_parameters: str | None = Field(description="The parameters used to call the tool. This should be a JSON object.", default=None)

class ToolCallOutput(BaseModel):
    tool_name: str = Field(description="The name of the tool that was called.")
    tool_output: str = Field(description="The output of the tool call.")

    def __str__(self):
        return f"{self.tool_name} returned the following output: {self.tool_output}"