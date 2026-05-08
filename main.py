"""
WWII Q&A System — Retrieval-Augmented Generation with Google Gemini API
KIT719 Natural Language Processing | University of Tasmania | 2025

4 routing modes dispatched by route_query():
  RAG_ONLY      — specific factual questions answered from ChromaDB vector search over WWII documents
  GEMINI_ONLY   — analytical/explanatory questions answered by Gemini's parametric knowledge
  TOOL_ONLY     — pure numerical calculations (e.g. date arithmetic) answered by ToolManager calculator
  RAG_AND_TOOLS — historical questions with a calculation component; combines document retrieval + calculator
"""

import yaml
import os
from typing import Dict, Any, List
from datetime import datetime

# Import Google Gemini (like in tutorials)
import google.generativeai as genai
from google.generativeai import types

# Import our custom modules
from rag_system import SimpleRAGSystem
from tools import ToolManager

class WWIIQASystem:
    """Enhanced QA system with 4 routing modes: RAG_ONLY, TOOL_ONLY, RAG_AND_TOOLS, GEMINI_ONLY"""

    def __init__(self, config_path: str = "config.yml"):
        # Load configuration
        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        # Configure Gemini API (like in tutorials)
        genai.configure(api_key=self.config['llm']['api_key'])
        self.model = genai.GenerativeModel(self.config['llm']['model_name'])

        # Initialize components
        self.rag_system = SimpleRAGSystem(config_path)
        self.tool_manager = ToolManager()

        # Load documents
        self.load_documents()

        print("✅ WWII QA System initialized with Gemini API (4 routing modes)")

    def load_documents(self):
        """Load WWII documents"""
        document_paths = []

        # Look for documents
        if os.path.exists("documents"):
            for file in os.listdir("documents"):
                if file.endswith(('.pdf', '.txt')):
                    document_paths.append(os.path.join("documents", file))

        # Fallback
        if os.path.exists("WWII-Complete-RAG-Document-Final.pdf"):
            document_paths.append("WWII-Complete-RAG-Document-Final.pdf")

        if document_paths:
            self.rag_system.load_documents(document_paths)
        else:
            print("⚠️  No documents found. Place WWII PDF in documents/ folder")

    def route_query(self, query: str) -> str:
        """Enhanced routing logic with 4 modes: RAG_ONLY, TOOL_ONLY, RAG_AND_TOOLS, GEMINI_ONLY"""
        query_lower = query.lower()

        # First check if needs calculation
        if self.tool_manager.needs_calculation(query):
            if any(word in query_lower for word in ['battle', 'war', 'wwii', 'world war', 'hitler', 'stalin']):
                return "RAG_AND_TOOLS"  # Historical context + calculation
            return "TOOL_ONLY"  # Pure calculation

        # Check for phrases that indicate wanting general knowledge vs document-specific
        general_knowledge_phrases = [
            'explain', 'what is', 'why did', 'how did', 'tell me about',
            'overview of', 'summary of', 'analysis of', 'significance of',
            'impact of', 'causes of', 'effects of', 'reasons for',
            'broadly speaking', 'in general', 'generally', 'overall'
        ]

        document_specific_phrases = [
            'according to', 'in the document', 'the text says', 'the source mentions',
            'what does the document say', 'cite', 'reference', 'evidence from',
            'proof from', 'based on the document', 'the material states'
        ]

        # Force GEMINI for general knowledge and explanation questions
        if any(phrase in query_lower for phrase in general_knowledge_phrases):
            return "GEMINI_ONLY"

        # Force RAG for document-specific questions
        if any(phrase in query_lower for phrase in document_specific_phrases):
            return "RAG_ONLY"

        # Smart routing based on question type
        analysis_keywords = ['why', 'how', 'explain', 'analysis', 'impact', 'significance', 'importance', 'role']
        factual_keywords = ['when', 'where', 'who', 'what happened', 'date', 'timeline']

        # Use Gemini for analysis and explanation questions
        if any(word in query_lower for word in analysis_keywords):
            return "GEMINI_ONLY"

        # Use RAG for specific factual questions
        if any(word in query_lower for word in factual_keywords):
            return "RAG_ONLY"

        # Default to RAG for historical facts
        return "RAG_ONLY"

    def call_gemini(self, prompt: str) -> str:
        """Call Gemini API (like in tutorials)"""
        try:
            response = self.model.generate_content(
                prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=self.config['llm']['temperature'],
                    max_output_tokens=self.config['llm']['max_tokens']
                )
            )
            return response.text
        except Exception as e:
            return f"Error calling Gemini: {str(e)}"

    def answer_with_rag(self, query: str) -> Dict[str, Any]:
        """Answer using RAG only - searches documents"""
        try:
            # Search for relevant context
            hits = self.rag_system.search(query)

            if not hits:
                return {
                    "answer": "I couldn't find relevant information in the WWII documents to answer your question.",
                    "method": "RAG",
                    "success": False
                }

            # Format context
            context = self.rag_system.get_context(hits)
            citations = self.rag_system.get_citations(hits)

            # Create prompt for Gemini
            prompt = f"""You are a World War II history expert. Answer the following question based ONLY on the provided context from historical documents.

Context from WWII documents:
{context}

Question: {query}

Instructions:
- Use ONLY information from the provided context
- Be factually accurate and detailed
- Cite the source documents when possible
- If the context doesn't contain enough information, say so clearly
- Do not add information from your general knowledge

Answer:"""

            # Call Gemini
            answer = self.call_gemini(prompt)

            # Add citations
            if citations:
                citation_text = "\n\n**Sources:**\n" + "\n".join([f"- {cite}" for cite in citations])
                answer += citation_text

            return {
                "answer": answer,
                "method": "RAG",
                "sources": citations,
                "context_chunks": len(hits),
                "success": True
            }

        except Exception as e:
            return {
                "answer": f"Error in RAG processing: {str(e)}",
                "method": "RAG",
                "success": False
            }

    def answer_with_gemini(self, query: str) -> Dict[str, Any]:
        """Answer using Gemini's knowledge only (no documents)"""
        try:
            # Create prompt for direct Gemini response
            prompt = f"""You are a World War II history expert. Answer the following question using your comprehensive knowledge of WWII history.

Question: {query}

Instructions:
- Provide comprehensive and accurate historical information
- Include specific dates, names, and details when relevant
- Explain the historical context and significance
- Structure your answer clearly with proper sections if needed
- If you're uncertain about specific details, acknowledge it
- Draw from your broad knowledge of WWII history

Answer:"""

            # Call Gemini directly
            answer = self.call_gemini(prompt)

            return {
                "answer": answer,
                "method": "GEMINI_ONLY",
                "source": "Gemini AI Historical Knowledge",
                "success": True
            }

        except Exception as e:
            return {
                "answer": f"Error using Gemini: {str(e)}",
                "method": "GEMINI_ONLY",
                "success": False
            }

    def answer_with_tools(self, query: str) -> Dict[str, Any]:
        """Answer using tools only - calculations"""
        try:
            # Use calculator
            calc_result = self.tool_manager.use_calculator(query)

            if calc_result.get("success"):
                # Create response with Gemini explanation
                prompt = f"""Provide a brief historical context for this calculation about World War II:

Question: {query}
Calculation Result: {calc_result.get('explanation', calc_result.get('result'))}

Provide historical context and significance in 2-3 sentences."""

                gemini_context = self.call_gemini(prompt)

                final_answer = f"**Calculation Result:**\n🧮 {calc_result['explanation']}\n\n**Historical Context:**\n{gemini_context}"

                return {
                    "answer": final_answer,
                    "method": "TOOLS",
                    "tool_result": calc_result,
                    "success": True
                }
            else:
                return {
                    "answer": f"Calculation error: {calc_result.get('error', 'Unknown error')}",
                    "method": "TOOLS",
                    "success": False
                }

        except Exception as e:
            return {
                "answer": f"Error using tools: {str(e)}",
                "method": "TOOLS",
                "success": False
            }

    def answer_with_both(self, query: str) -> Dict[str, Any]:
        """Answer using both RAG and tools - documents + calculations"""
        try:
            # Get historical context from documents
            hits = self.rag_system.search(query)
            context = self.rag_system.get_context(hits)
            citations = self.rag_system.get_citations(hits)

            # Use calculator
            calc_result = self.tool_manager.use_calculator(query)

            # Create combined prompt
            prompt = f"""You are a World War II expert. Answer the question using both the historical context from documents and calculation result.

Historical Context from WWII documents:
{context}

Question: {query}

"""
            if calc_result.get("success"):
                prompt += f"Calculation Result: {calc_result['explanation']}\n\n"

            prompt += """Instructions:
- Combine the historical information from documents with the calculation
- Provide comprehensive answer with historical significance
- Be factually accurate
- Use both the document context and calculation results

Answer:"""

            # Call Gemini
            answer = self.call_gemini(prompt)

            # Add calculation details
            if calc_result.get("success"):
                answer += f"\n\n**Calculation:**\n🧮 {calc_result['explanation']}"

            # Add citations
            if citations:
                citation_text = "\n\n**Sources:**\n" + "\n".join([f"- {cite}" for cite in citations])
                answer += citation_text

            return {
                "answer": answer,
                "method": "RAG_AND_TOOLS",
                "sources": citations,
                "tool_result": calc_result,
                "context_chunks": len(hits),
                "success": True
            }

        except Exception as e:
            return {
                "answer": f"Error in combined processing: {str(e)}",
                "method": "RAG_AND_TOOLS",
                "success": False
            }

    def answer_query(self, query: str) -> Dict[str, Any]:
        """Main method to answer queries - now with 4 routing modes"""
        if not query.strip():
            return {
                "answer": "Please ask a question about World War II history.",
                "method": "NONE",
                "success": False
            }

        try:
            # Route the query (returns one of 4 options)
            routing = self.route_query(query)
            print(f"🧭 Routing decision: {routing} for query: '{query[:50]}...'")

            # Process based on routing
            if routing == "RAG_ONLY":
                result = self.answer_with_rag(query)
            elif routing == "TOOL_ONLY":
                result = self.answer_with_tools(query)
            elif routing == "RAG_AND_TOOLS":
                result = self.answer_with_both(query)
            elif routing == "GEMINI_ONLY":
                result = self.answer_with_gemini(query)
            else:
                # Fallback to Gemini for unknown routing
                result = self.answer_with_gemini(query)

            # Add metadata
            result["routing"] = routing
            result["timestamp"] = datetime.now().isoformat()
            result["query"] = query

            return result

        except Exception as e:
            return {
                "answer": f"System error: {str(e)}",
                "method": "ERROR",
                "success": False,
                "query": query,
                "timestamp": datetime.now().isoformat()
            }


if __name__ == "__main__":
    # Initialize system
    qa_system = WWIIQASystem()

    # Test queries for all 4 routing modes
    test_queries = [
        # RAG_ONLY - specific facts from documents
        "When did World War II start?",
        "What does the document say about Operation Barbarossa?",

        # GEMINI_ONLY - general knowledge and explanations
        "Explain why World War II started",
        "What is the significance of D-Day?",
        "How did the Holocaust happen?",

        # TOOL_ONLY - calculations
        "Calculate 1945 - 1939",

        # RAG_AND_TOOLS - documents + calculations
        "How long did the Battle of Stalingrad last?",
        "Calculate the duration between Pearl Harbor and D-Day and tell me about these events"
    ]

    for query in test_queries:
        print(f"\n{'='*60}")
        print(f"Query: {query}")
        print(f"{'='*60}")

        result = qa_system.answer_query(query)
        print(f"Routing: {result.get('routing', 'Unknown')}")
        print(f"Method: {result['method']}")
        print(f"Success: {result['success']}")
        print(f"Answer: {result['answer'][:200]}...")
        print()
