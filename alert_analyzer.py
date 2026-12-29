from pydantic import BaseModel, Field
from typing import List, Literal


class SecurityAlertAnalysis(BaseModel):

    alert_type: str = Field(
        description="Type of security alert"
    )

    severity: Literal["Low", "Medium", "High", "Critical"]

    evidence: List[str] = Field(
        description="Facts directly observed in the alert"
    )

    potential_risks: List[str]

    recommendations: List[str]

    confidence: float = Field(
        ge=0,
        le=1,
        description="Confidence in the analysis"
    )


from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser

from src.llm.model import get_chat_model

parser = PydanticOutputParser(
    pydantic_object=SecurityAlertAnalysis
)



prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        You are an expert SOC security analyst.

        Analyze the provided security alert.

        Rules:
        1. Separate observed facts from assumptions.
        2. Never invent missing information.
        3. Assess severity based on available evidence.
        4. Give practical defensive recommendations.
        5. Do not claim an account is compromised without
           sufficient evidence.

        {format_instructions}
        """
    ),
    (
        "human",
        "Analyze this security alert:\n{alert}"
    )
])


def build_alert_analyzer():

    model = get_chat_model()

    chain = prompt | model | parser

    return chain