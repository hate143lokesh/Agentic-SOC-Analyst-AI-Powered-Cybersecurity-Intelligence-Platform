
from sentence_transformers import CrossEncoder

from src.rag.retriever import get_retriever


def rerank_documents(query, documents, top_n=3):

    model = CrossEncoder(
        "cross-encoder/ms-marco-MiniLM-L-6-v2"
    )

    pairs = [
        (query, doc.page_content)
        for doc in documents
    ]

    scores = model.predict(pairs)

    ranked_documents = sorted(
        zip(documents, scores),
        key=lambda item: item[1],
        reverse=True
    )

    return ranked_documents[:top_n]


def search_with_reranking(query):

    retriever, client = get_retriever()

    try:
        documents = retriever.invoke(query)

        ranked_documents = rerank_documents(
            query,
            documents,
            top_n=3
        )

        return ranked_documents

    finally:
        client.close()
