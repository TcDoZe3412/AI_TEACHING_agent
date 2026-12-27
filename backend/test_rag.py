from backend.rag_service import get_relevant_context

question = "What is oxidation?"

context = get_relevant_context(question)

print("\nStudent Question:", question)

print("\nRetrieved Context:\n")

print(context)