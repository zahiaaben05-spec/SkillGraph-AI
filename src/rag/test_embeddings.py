from embeddings import JobEmbeddingModel

model = JobEmbeddingModel()

texts = [
    "Data Analyst with Python, SQL and Power BI skills",
    "Analyste de données maîtrisant Python, SQL et Power BI",
    "Technicien de maintenance industrielle"
]

vectors = model.encode(texts)

print("\nEmbedding shape:", vectors.shape)
print("Vector dimension:", len(vectors[0]))
print("First 10 values:", vectors[0][:10])