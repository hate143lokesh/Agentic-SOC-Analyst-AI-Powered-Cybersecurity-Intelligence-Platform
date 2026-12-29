from langchain_classic.retrievers import MultiQueryRetriever

from src.llm.model import get_chat_model
from src.rag.retriever import get_retriever


def get_multi_query_retriever():

    retriever, client = get_retriever()

    model = get_chat_model()

    multi_query_retriever = MultiQueryRetriever.from_llm(
        retriever=retriever,
        llm=model
    )

    return multi_query_retriever, client