from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from src.llm.model import get_chat_model
from src.rag.retriever import get_retriever


prompt = ChatPromptTemplate.from_template("""
You are an expert SOC analyst.

Answer the user's question using the retrieved cybersecurity context.

Rules:
1. Prioritize the retrieved context.
2. Do not invent facts that are not present in the context.
3. If information is insufficient, clearly say so.
4. Give practical defensive recommendations.
5. Mention the source names used in your answer.

Retrieved Context:
{context}

User Question:
{question}

Answer:
""")


def build_rag_chain():

    retriever, client = get_retriever()

    model = get_chat_model()

    chain = prompt | model | StrOutputParser()

    return retriever, chain, client