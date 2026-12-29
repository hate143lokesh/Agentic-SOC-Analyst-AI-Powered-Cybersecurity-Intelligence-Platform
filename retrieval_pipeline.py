
from src.rag.retriever import get_retriever
from src.rag.reranker import rerank_documents


def retrieve_context(query: str, top_n: int = 3):

    # Step 1: Get the MMR retriever and Qdrant client
    retriever, client = get_retriever()

    try:
        # Step 2: Retrieve relevant documents
        documents = retriever.invoke(query)

        # Step 3: Rerank retrieved documents
        ranked_documents = rerank_documents(
            query=query,
            documents=documents,
            top_n=top_n
        )

        # Step 4: Extract final documents
        final_documents = [
            document
            for document, score in ranked_documents
        ]

        # Step 5: Return documents and scores
        return [
            {
                "content": document.page_content,
                "metadata": document.metadata,
                "score": float(score)
            }
            for document, score in ranked_documents
        ]

    finally:
        client.close()
