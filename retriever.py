def retrieve_docs(db, query):
    docs = db.similarity_search(query, k=3)
    return docs