import chromadb
from utils.embeddings import get_embedding_model

# Initialize ChromaDB client
client = chromadb.Client()

# Create collection
collection = client.get_or_create_collection(
    name="documents"
)

# Load embedding model
model = get_embedding_model()


def store_document(text):
    """
    Split document into chunks and store embeddings.
    """

    # Clear previous document
    try:
        collection.delete(where={})
    except Exception:
        pass

    chunk_size = 500
    chunks = []

    for i in range(0, len(text), chunk_size):
        chunks.append(text[i:i + chunk_size])

    embeddings = model.encode(chunks).tolist()

    ids = [str(i) for i in range(len(chunks))]

    collection.add(
        ids=ids,
        documents=chunks,
        embeddings=embeddings
    )


def search_document(query):
    """
    Search similar chunks.
    """

    embedding = model.encode(query).tolist()

    results = collection.query(
        query_embeddings=[embedding],
        n_results=3
    )

    return results["documents"][0]