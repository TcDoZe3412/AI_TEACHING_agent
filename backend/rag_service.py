
from pathlib import Path
import faiss
import numpy as np
from langchain_text_splitters import RecursiveCharacterTextSplitter

from sentence_transformers import SentenceTransformer
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

# Find the project folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Locate the chapter file
CHAPTER_FILE = PROJECT_ROOT / "knowledgebase" / "chapter1.txt"


def load_chapter():

    # Read the chapter
    text = CHAPTER_FILE.read_text(encoding="utf-8")

    return text


def create_chunks(text):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=80,
        separators=[
            "\n\n",
            "\n",
            ". ",
            "? ",
            "! ",
            " ",
            ""
        ]
    )

    chunks = splitter.split_text(text)

    return chunks

def create_embeddings(chunks):

    # Convert each text chunk into a numerical vector
    embeddings = embedding_model.encode(
        chunks,
        convert_to_numpy=True
    )

    return embeddings


def create_faiss_index(embeddings):

    # Get the number of dimensions in each vector
    dimension = embeddings.shape[1]

    # Create a FAISS index
    index = faiss.IndexFlatL2(dimension)

    # Convert embeddings into float32
    embeddings = np.array(embeddings, dtype="float32")

    # Store vectors in FAISS
    index.add(embeddings)

    return index


def retrieve_chunks(question, index, chunks, top_k=2):

    # Step 1: Convert the student's question into an embedding
    question_embedding = embedding_model.encode(
        [question],
        convert_to_numpy=True
    )

    # Step 2: Convert the embedding to float32
    question_embedding = np.array(
        question_embedding,
        dtype="float32"
    )

    # Step 3: Search FAISS for similar vectors
    distances, indices = index.search(
        question_embedding,
        top_k
    )

    # Step 4: Retrieve the corresponding text chunks
    results = []

    for distance, i in zip(distances[0], indices[0]):
        if i != -1:
            results.append(chunks[i])

    return results


# Build the knowledge base when this module loads

chapter_text = load_chapter()

chunks = create_chunks(chapter_text)

embeddings = create_embeddings(chunks)

faiss_index = create_faiss_index(embeddings)


def get_relevant_context(question):

    results = retrieve_chunks(
        question,
        faiss_index,
        chunks,
        top_k=2
    )

    context = "\n\n".join(results)

    return context