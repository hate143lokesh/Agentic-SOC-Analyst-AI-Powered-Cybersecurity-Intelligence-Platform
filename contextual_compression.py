from langchain_classic.retrievers import ContextualCompressionRetriever
from langchain_classic.retrievers.document_compressors import LLMChainExtractor

from src.llm.model import get_chat_model
from src.rag.retriever import get_retriever


def get_compression_retriever():

    base_retriever, client = get_retriever()

    model = get_chat_model()

    compressor = LLMChainExtractor.from_llm(model)

    compression_retriever = ContextualCompressionRetriever(
        base_compressor=compressor,
        base_retriever=base_retriever
    )

    return compression_retriever, client
