# migrate.py
from dotenv import load_dotenv
load_dotenv() # Tải các biến môi trường từ file .env

import pandas as pd
from neo4j import GraphDatabase
import numpy as np
import json
import os
from build_context_macroeconomics.master import build_context_master
import vertexai
from vertexai.language_models import TextEmbeddingModel
import google.auth

class Neo4jMigrator:
    def __init__(self, uri, user, password):
        if not all([uri, user, password]):
            raise ValueError("Neo4j credentials are not fully configured in .env file.")
        self.driver = GraphDatabase.driver(uri, auth=(user, password))
        
        try:
            print("Initializing Google Vertex AI client...")
            # Set the GOOGLE_APPLICATION_CREDENTIALS environment variable
            credentials_path = 'gcp_creds/stocksgpt-463809-600cf26ea0b7.json'
            os.environ['GOOGLE_APPLICATION_CREDENTIALS'] = credentials_path
            
            # Initialize Vertex AI
            credentials, project_id = google.auth.default()
            vertexai.init(project=project_id, credentials=credentials)
            self.vertex_model = TextEmbeddingModel.from_pretrained("gemini-embedding-001")
            print("Google Vertex AI client initialized.")
        except Exception as e:
            print(f"Error initializing Vertex AI client: {e}")
            print("Please ensure your GCP credentials are correctly configured.")
            raise

    def close(self):
        self.driver.close()

    def _create_node_tx(self, tx, record):
        query = (
            "CREATE (n:Macroeconomics {" 
            "  nodeId: $nodeId, "
            "  context: $context, "
            "  embedding: $embedding, "
            "  year: $year, "
            "  month: $month, "
            "  quarter: $quarter, "
            "  norm_id: $norm_id, "
            "  norm_name: $norm_name, "
            "  norm_type_id: $norm_type_id, "
            "  norm_type_name: $norm_type_name, "
            "  norm_value: $norm_value, "
            "  unit_code: $unit_code, "
            "  from_source: $from_source "
            "})"
        )
        tx.run(query, **record)

    def get_embedding_for_text(self, text, model_name="gemini-embedding-001"):
        """Generates an embedding for the given text using Vertex AI."""
        embedding = self.vertex_model.get_embeddings(
            [text],  # API expects a list of strings
            output_dimensionality=1536
        )
        return embedding[0].values  # Return the first (and only) embedding

    def process_and_migrate_data(self, csv_path):
        try:
            df = pd.read_csv(csv_path)
            print(f"Loaded {len(df)} records from {csv_path}")
        except FileNotFoundError:
            print(f"Error: The file was not found at {csv_path}")
            return

        df.replace(np.nan, '', inplace=True)
        df['norm_value'] = pd.to_numeric(df['norm_value'], errors='coerce').fillna(0.0)

        print("Deleting old 'Macroeconomics' nodes to prevent duplicates...")
        with self.driver.session() as session:
            session.run("MATCH (n:Macroeconomics) DETACH DELETE n")
        print("Old nodes deleted.")

        with self.driver.session() as session:
            for index, row in df.iterrows():
                print(f"--- Processing record id: {row['id']} ---")
                # 1. Create context string
                row_as_dict = row.to_dict()
                row_as_dict['id_'] = row_as_dict.pop('id')
                context = build_context_master(**row_as_dict)

                # Bỏ qua nếu context rỗng
                if not context or context.isspace():
                    print(f"  [WARNING] Context is empty for record id: {row['id']}. Skipping.")
                    continue

                # 2. Get embedding for this single context
                try:
                    print(f"  Getting embedding for context: \"{context[:80]}...\"")
                    embedding = self.get_embedding_for_text(context)
                except Exception as e:
                    print(f"  [ERROR] Could not get embedding for record id: {row['id']}. Skipping.")
                    print(f"  Vertex AI API Error: {e}")
                    continue

                # 3. Prepare record and write to Neo4j
                record = {
                    'nodeId': row['id'],
                    'context': context,
                    'embedding': embedding,
                    'year': row['report_year'],
                    'month': row['report_month'],
                    'quarter': row['report_quarter'],
                    'norm_id': row['norm_id'],
                    'norm_name': row['norm_name'],
                    'norm_type_id': row['norm_type_id'],
                    'norm_type_name': row['norm_type_name'],
                    'norm_value': row['norm_value'],
                    'unit_code': row['unit_code'],
                    'from_source': row['from_source']
                }
                session.execute_write(self._create_node_tx, record)
                print(f"  Successfully created node for record id: {row['id']}")

if __name__ == "__main__":
    try:
        neo4j_uri = os.getenv("NEO4J_URI")
        neo4j_user = os.getenv("NEO4J_USER")
        neo4j_password = os.getenv("NEO4J_PASSWORD")

        migrator = Neo4jMigrator(neo4j_uri, neo4j_user, neo4j_password)
        
        csv_file = 'data/stx_eco_macroeconomics_202508060003.csv'
        
        print("Starting data migration process with Google Vertex AI (Gemini) embeddings...")
        migrator.process_and_migrate_data(csv_file)
        print("---")
        print("Migration complete.")

        migrator.close()
        print("Neo4j connection closed.")
        print("\nRECOMMENDED NEXT STEPS:")
        print("1. Ensure your GCP and Neo4j credentials are correct in the .env file.")
        print("2. Create the vector index in Neo4j for Gemini embeddings with 1536 dimensions:")
        print("   CREATE VECTOR INDEX `macroeconomics-gemini-index` FOR (n:Macroeconomics) ON (n.embedding)")
        print("   OPTIONS {indexConfig: {`vector.dimensions`: 1536, `vector.similarity_function`: 'cosine'}}")
        print("3. Use search.py to query your data.")

    except Exception as e:  
        print(f"An error occurred: {e}")