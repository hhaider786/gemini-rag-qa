"""
Simple RAG System for WWII Historical QA using ChromaDB and sentence-transformers
Based on KIT719 tutorial patterns
"""

import os
import yaml
import PyPDF2
from typing import List, Dict, Any
import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction

class SimpleRAGSystem:
    """Simple RAG system following tutorial patterns"""
    
    def __init__(self, config_path: str = "config.yml"):
        # Load configuration
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)
        
        # Initialize ChromaDB (like in tutorials)
        self.embed_fn = SentenceTransformerEmbeddingFunction(
            model_name=self.config['rag']['embedding_model']
        )
        self.client = chromadb.Client()
        self.collection = None
        self.document_loaded = False
    
    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """
        Simple chunking function based on word count (like in tutorials)
        """
        words = text.split()
        chunks = []
        i = 0
        
        while i < len(words):
            chunk = " ".join(words[i:i + chunk_size])
            chunks.append(chunk)
            i = max(1, i + chunk_size - overlap)
            
            if i >= len(words):
                break
        
        return chunks
    
    def load_pdf(self, file_path: str) -> str:
        """Load text from PDF file using PyPDF2"""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text()
                return text
        except Exception as e:
            print(f"Error reading PDF: {str(e)}")
            return ""
    
    def load_documents(self, file_paths: List[str]):
        """Load and process documents into ChromaDB"""
        print("Loading documents...")
        
        # Create collection
        collection_name = "wwii_documents"
        try:
            self.collection = self.client.get_or_create_collection(
                name=collection_name,
                embedding_function=self.embed_fn
            )
        except Exception:
            self.collection = self.client.create_collection(
                name=collection_name,
                embedding_function=self.embed_fn
            )
        
        all_chunks = []
        all_ids = []
        all_metadatas = []
        
        for file_path in file_paths:
            if not os.path.exists(file_path):
                print(f"Warning: File not found: {file_path}")
                continue
            
            print(f"Loading: {file_path}")
            
            # Load document text
            if file_path.endswith('.pdf'):
                text = self.load_pdf(file_path)
            else:
                with open(file_path, 'r', encoding='utf-8') as f:
                    text = f.read()
            
            if not text:
                continue
            
            # Chunk the text
            chunks = self.chunk_text(
                text, 
                chunk_size=self.config['rag']['chunk_size'],
                overlap=self.config['rag']['chunk_overlap']
            )
            
            # Prepare for ChromaDB
            for i, chunk in enumerate(chunks):
                chunk_id = f"{os.path.basename(file_path)}_chunk_{i}"
                all_chunks.append(chunk)
                all_ids.append(chunk_id)
                all_metadatas.append({
                    'source': os.path.basename(file_path),
                    'chunk_id': i
                })
            
            print(f"Created {len(chunks)} chunks from {file_path}")
        
        if all_chunks:
            # Add to ChromaDB collection
            self.collection.upsert(
                ids=all_ids,
                documents=all_chunks,
                metadatas=all_metadatas
            )
            
            self.document_loaded = True
            print(f"✅ RAG system ready with {len(all_chunks)} chunks")
        else:
            print("❌ No documents loaded successfully")
    
    def search(self, query: str, k: int = None) -> List[Dict[str, Any]]:
        """Search for relevant chunks using ChromaDB"""
        if not self.document_loaded:
            return []
        
        k = k or self.config['rag']['top_k']
        
        # Perform similarity search
        results = self.collection.query(
            query_texts=[query],
            n_results=k
        )
        
        # Format results
        hits = []
        if results['ids'] and results['ids'][0]:
            for i in range(len(results['ids'][0])):
                hit = {
                    'id': results['ids'][0][i],
                    'text': results['documents'][0][i],
                    'metadata': results['metadatas'][0][i],
                    'distance': results['distances'][0][i] if results.get('distances') else 0
                }
                hits.append(hit)
        
        return hits
    
    def get_context(self, hits: List[Dict[str, Any]]) -> str:
        """Format search results as context string"""
        if not hits:
            return "No relevant context found."
        
        context_parts = []
        for i, hit in enumerate(hits, 1):
            context_parts.append(f"[Context {i}] {hit['text']}")
        
        return "\n\n".join(context_parts)
    
    def get_citations(self, hits: List[Dict[str, Any]]) -> List[str]:
        """Extract citations from search results"""
        citations = []
        for hit in hits:
            citation = f"{hit['metadata']['source']} (chunk {hit['metadata']['chunk_id']})"
            citations.append(citation)
        return citations
