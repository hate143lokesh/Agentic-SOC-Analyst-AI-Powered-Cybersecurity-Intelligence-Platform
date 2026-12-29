
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient

from src.rag.embeddings import get_embedding_model


COLLECTION_NAME = "soc_knowledge_base"


def get_retriever():

    embeddings = get_embedding_model()

    client = QdrantClient(
        path="./vectorstore/qdrant_db"
    )

    vector_store = QdrantVectorStore(
        client=client,
        collection_name=COLLECTION_NAME,
        embedding=embeddings
    )

    retriever = vector_store.as_retriever(
    search_type="mmr",
    search_kwargs={
        "k": 3,
        "fetch_k": 10,
        "lambda_mult": 0.5
    }
)

    return retriever, client
