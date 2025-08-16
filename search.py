# search.py
from dotenv import load_dotenv
load_dotenv() # Tải các biến môi trường từ file .env

import os
import json
from neo4j import GraphDatabase
import vertexai
from vertexai.generative_models import GenerativeModel, GenerationConfig
from vertexai.language_models import TextEmbeddingModel

class Neo4jHybridSearch:
    def __init__(self, uri, user, password):
        # --- Neo4j and Vertex AI initializations ---
        if not all([uri, user, password]):
            raise ValueError("Neo4j credentials are not fully configured in .env file.")
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        
        # Set the GOOGLE_APPLICATION_CREDENTIALS environment variable
        credentials_path = 'gcp_creds/stocksgpt-463809-600cf26ea0b7.json'
        os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = credentials_path

        # --- Vertex AI Initialization ---
        try:
            print("Initializing Google Cloud Vertex AI client for generation and embeddings...")
            self.gcp_project = os.getenv("GOOGLE_CLOUD_PROJECT")
            self.gcp_location = os.getenv("GOOGLE_CLOUD_LOCATION")
            self.vertex_model_name = os.getenv("VERTEX_AI_MODEL")
            self.vertex_temperature = float(os.getenv("VERTEX_AI_TEMPERATURE", 0.0))
            self.vertex_max_tokens = int(os.getenv("VERTEX_AI_MAX_TOKENS", 2048))

            if not all([self.gcp_project, self.gcp_location, self.vertex_model_name]):
                raise ValueError("Google Cloud/Vertex AI config not set in .env file.")

            vertexai.init(project=self.gcp_project, location=self.gcp_location)
            self.vertex_model = GenerativeModel(self.vertex_model_name)
            self.embedding_model = TextEmbeddingModel.from_pretrained("gemini-embedding-001")
            print("Vertex AI client initialized.")
        except Exception as e:
            print(f"Error initializing Vertex AI client: {e}")
            print("Please ensure you have run 'gcloud auth application-default login'")
            raise

    def close(self):
        self.driver.close()

    def get_embedding_for_query(self, text, model_name="gemini-embedding-001"):
        """Generates an embedding for the given text using Vertex AI."""
        embedding = self.embedding_model.get_embeddings(
            [text],  # API expects a list of strings
            output_dimensionality=1536
        )
        return embedding[0].values  # Return the first (and only) embedding

    def hybrid_search(self, query_text, vector_index, ft_index, top_k=5):
        query_vector = self.get_embedding_for_query(query_text)
        with self.driver.session() as session:
            vector_results = session.execute_read(self._vector_search_tx, vector_index, query_vector, top_k)
            fulltext_results = session.execute_read(self._fulltext_search_tx, ft_index, query_text, top_k)
        
        merged_results = {res['nodeId']: res for res in vector_results}
        for res in fulltext_results:
            if res['nodeId'] not in merged_results:
                merged_results[res['nodeId']] = res
        return list(merged_results.values())

    def generate_final_answer(self, query, search_results):
        if not search_results:
            return "Không tìm thấy thông tin nào liên quan trong cơ sở dữ liệu."

        # Construct the prompt for the LLM
        context_str = "\n---\n".join([res['context'] for res in search_results])
        prompt = f"""Bạn là một trợ lý AI phân tích dữ liệu kinh tế vĩ mô. Dựa vào thông tin ngữ cảnh được cung cấp dưới đây, hãy trả lời câu hỏi của người dùng một cách súc tích và chính xác. Nếu thông tin không có trong ngữ cảnh, hãy nói rằng bạn không tìm thấy thông tin.

Ngữ cảnh:
---
{context_str}
---

Câu hỏi: {query}

Câu trả lời:"""

        print("\nSending request to Vertex AI Gemini to generate final answer...")
        generation_config = GenerationConfig(
            temperature=self.vertex_temperature,
            max_output_tokens=self.vertex_max_tokens,
        )
        response = self.vertex_model.generate_content(prompt, generation_config=generation_config)
        return response.text

    @staticmethod
    def _vector_search_tx(tx, index_name, query_vector, top_k=5):
        query = (
            "CALL db.index.vector.queryNodes($index_name, $top_k, $query_vector) "
            "YIELD node, score "
            "RETURN node.nodeId AS nodeId, node.context AS context, node.norm_name AS norm_name, "
            "node.year AS year, node.month AS month, node.quarter AS quarter, "
            "node.norm_value AS norm_value, score, 'vector' AS search_type"
        )
        result = tx.run(query, index_name=index_name, top_k=top_k, query_vector=query_vector)
        return [record.data() for record in result]

    @staticmethod
    def _fulltext_search_tx(tx, index_name, query_text, top_k=5):
        query = (
            "CALL db.index.fulltext.queryNodes($index_name, $query_text, {limit: $top_k}) "
            "YIELD node, score "
            "RETURN node.nodeId AS nodeId, node.context AS context, node.norm_name AS norm_name, "
            "node.year AS year, node.month AS month, node.quarter AS quarter, "
            "node.norm_value AS norm_value, score, 'fulltext' AS search_type"
        )
        result = tx.run(query, index_name=index_name, query_text=query_text, top_k=top_k)
        return [record.data() for record in result]

if __name__ == "__main__":
    searcher = None
    try:
        searcher = Neo4jHybridSearch(os.getenv("NEO4J_URI"), os.getenv("NEO4J_USER"), os.getenv("NEO4J_PASSWORD"))

        vector_index_name = "macroeconomics-gemini-index"
        fulltext_index_name = "macroeconomics-fulltext-index"
        query_text = "Chỉ số xăng dầu nhập khẩu năm 2024 là bao nhiêu?"

        print(f"\nPerforming Hybrid Search for query: '{query_text}'")
        search_results = searcher.hybrid_search(query_text, vector_index_name, fulltext_index_name)

        # --- Display Raw Search Results ---
        print("\n--- Raw Search Results (Nodes & Scores) ---")
        if search_results:
            for record in search_results:
                print(f"  - Type: {record.get('search_type', 'N/A')}, Score: {record.get('score', 0.0):.4f}")
                print(f"    Node ID: {record.get('nodeId', 'N/A')}")
                print(f"    Norm Name: {record.get('norm_name', 'N/A')}")
                print(f"    Context: {record.get('context', 'N/A')}")
                print(f"    Year: {record.get('year', 'N/A')}, Month: {record.get('month', 'N/A')}, Quarter: {record.get('quarter', 'N/A')}")
                print(f"    Value: {record.get('norm_value', 'N/A')}")
                print("---")
        else:
            print("No raw search results found.")
        # --- End Raw Search Results ---

        final_answer = searcher.generate_final_answer(query_text, search_results)

        print("\n--- Final Answer from Gemini ---")
        print(final_answer)

    except ValueError as e:
        print(f"Configuration Error: {e}")
    except Exception as e:
        print(f"An error occurred: {e}")
    finally:
        if searcher:
            searcher.close()
            print("\nNeo4j connection closed.")