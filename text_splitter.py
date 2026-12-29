from langchain_text_splitters import RecursiveCharacterTextSplitter

from src.rag.document_loader import load_sample_documents


def split_documents():

    # Load documents
    documents = load_sample_documents()

    # Create text splitter
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100,
        separators=["\n\n", "\n", " ", ""]
    )

    # Split documents
    chunks = splitter.split_documents(documents)

    return chunks