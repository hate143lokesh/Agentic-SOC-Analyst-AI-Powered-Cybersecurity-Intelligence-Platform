
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams

from src.rag.embeddings import get_embedding_model
from src.rag.text_splitter import split_documents


COLLECTION_NAME = "soc_knowledge_base"


def create_vector_store():

    embeddings = get_embedding_model()
    chunks = split_documents()

    client = QdrantClient(
        path="./vectorstore/qdrant_db"
    )

    try:
        vector_size = len(
            embeddings.embed_query("SOC security alert")
        )

        if client.collection_exists(COLLECTION_NAME):
            client.delete_collection(COLLECTION_NAME)

        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=vector_size,
                distance=Distance.COSINE
            )
        )

        vector_store = QdrantVectorStore(
            client=client,
            collection_name=COLLECTION_NAME,
            embedding=embeddings
        )

        vector_store.add_documents(chunks)

        return vector_store

    except Exception:
        client.close()
        raise
