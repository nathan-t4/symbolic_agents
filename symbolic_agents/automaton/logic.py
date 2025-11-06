from pydantic import BaseModel
from typing import Tuple, List

class AP(BaseModel):
    name: str
    description: str

    def __hash__(self):
        return hash((self.name, self.description))

class TemporalLogicFormula(BaseModel):
    constraint: Tuple

class TemporalLogicFormulaDatabase(BaseModel):
    formulas: List[TemporalLogicFormula]