CREATE VECTOR INDEX `macroeconomics-gemini-index` FOR (n:Macroeconomics) ON (n.embedding)
    OPTIONS {
      indexConfig: {
        `vector.dimensions`: 1536,
        `vector.similarity_function`: 'cosine'
      }
    }