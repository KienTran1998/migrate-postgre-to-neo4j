<!--    CREATE VECTOR INDEX `macroeconomics-cohere-index` FOR (n:Macroeconomics) ON (n.embedding)
        OPTIONS {
          indexConfig: {
            `vector.dimensions`: 1024,
            `vector.similarity_function`: 'cosine'
          }
        } -->