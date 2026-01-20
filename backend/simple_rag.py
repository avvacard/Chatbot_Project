import os
import logging
from typing import List, Dict, Any
from pathlib import Path
import PyPDF2
import openai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class SimplePDFProcessor:
    def __init__(self):
        pass
    
    def extract_text_from_pdf(self, pdf_path: str) -> str:
        """Extract text from PDF file"""
        try:
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                return text
        except Exception as e:
            logger.error(f"Error extracting text from {pdf_path}: {str(e)}")
            return ""
    
    def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Split text into chunks"""
        if not text.strip():
            return []
        
        chunks = []
        start = 0
        
        while start < len(text):
            end = start + chunk_size
            if end > len(text):
                end = len(text)
            
            chunk = text[start:end]
            chunks.append(chunk)
            
            if end == len(text):
                break
                
            start = end - overlap
        
        return chunks
    
    def process_pdf_directory(self, pdf_directory: str) -> Dict[str, List[str]]:
        """Process all PDFs in a directory and return document chunks"""
        documents = {}
        pdf_path = Path(pdf_directory)
        
        for pdf_file in pdf_path.glob("*.pdf"):
            logger.info(f"Processing {pdf_file.name}")
            text = self.extract_text_from_pdf(str(pdf_file))
            
            if text.strip():
                chunks = self.chunk_text(text)
                documents[pdf_file.name] = chunks
                logger.info(f"Created {len(chunks)} chunks from {pdf_file.name}")
        
        logger.info(f"Processed {len(documents)} PDF files")
        return documents

class SimpleRAGChatbot:
    def __init__(self, openai_api_key: str, pdf_directory: str):
        self.openai_api_key = openai_api_key
        self.pdf_directory = pdf_directory
        self.documents = {}
        self.pdf_processor = SimplePDFProcessor()
        
        # Set OpenAI API key
        openai.api_key = self.openai_api_key
        
        # Initialize the system
        self._load_documents()
    
    def _load_documents(self):
        """Load and process PDF documents"""
        try:
            self.documents = self.pdf_processor.process_pdf_directory(self.pdf_directory)
            logger.info(f"Loaded {len(self.documents)} documents into knowledge base")
        except Exception as e:
            logger.error(f"Error loading documents: {str(e)}")
            raise
    
    def _find_relevant_chunks(self, question: str, max_chunks: int = 6) -> List[Dict[str, str]]:
        """Find relevant chunks based on question keywords"""
        question_lower = question.lower()
        relevant_chunks = []
        
        # Improve keyword extraction - filter out common words and normalize
        stop_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'are', 'was', 'were', 'be', 'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will', 'would', 'could', 'should'}
        
        # Extract meaningful keywords
        raw_keywords = question_lower.replace('-', ' ').replace('.', '').split()
        keywords = [word for word in raw_keywords if len(word) > 2 and word not in stop_words]
        
        # Add some key phrases as single entities
        question_normalized = question_lower.replace('-', ' ')
        key_phrases = ['flexible working', 'step by step', 'response deadline', 'submitting request', 'manager response']
        
        for doc_name, chunks in self.documents.items():
            doc_chunks = []
            for i, chunk in enumerate(chunks):
                chunk_lower = chunk.lower()
                chunk_normalized = chunk_lower.replace('-', ' ')
                
                # Count keyword matches
                keyword_score = sum(1 for keyword in keywords if keyword in chunk_normalized)
                
                # Count phrase matches (higher weight)
                phrase_score = sum(2 for phrase in key_phrases if phrase in chunk_normalized)
                
                total_score = keyword_score + phrase_score
                
                # More lenient threshold - include if we have meaningful matches
                if total_score >= 1 or any(len(keyword) > 5 and keyword in chunk_normalized for keyword in keywords):
                    doc_chunks.append({
                        'text': chunk,
                        'source': doc_name,
                        'chunk_id': i,
                        'score': total_score
                    })
            
            # Sort chunks within this document and take the best ones
            if doc_chunks:
                doc_chunks.sort(key=lambda x: x['score'], reverse=True)
                relevant_chunks.extend(doc_chunks[:2])  # Take top 2 chunks per document
        
        # Sort by relevance score and return top chunks
        relevant_chunks.sort(key=lambda x: x['score'], reverse=True)
        
        # Debug logging
        logger.info(f"Found {len(relevant_chunks)} chunks for question: '{question[:50]}...'")
        if relevant_chunks:
            logger.info(f"Top chunk sources: {[chunk['source'] for chunk in relevant_chunks[:3]]}")
        
        return relevant_chunks[:max_chunks]
    
    def _create_context(self, chunks: List[Dict[str, str]]) -> str:
        """Create context string from relevant chunks"""
        context_parts = []
        for chunk in chunks:
            context_parts.append(f"Document: {chunk['source']}\nContent: {chunk['text']}\n")
        return "\n".join(context_parts)
    
    def ask_question(self, question: str) -> Dict[str, Any]:
        """Ask a question and get an answer with sources"""
        try:
            # Find relevant chunks
            relevant_chunks = self._find_relevant_chunks(question)
            
            if not relevant_chunks:
                return {
                    "answer": "I don't have information about that in the provided HR documents.",
                    "sources": [],
                    "question": question
                }
            
            # Create context
            context = self._create_context(relevant_chunks)
            
            # Create prompt
            prompt = f"""You are an AI assistant specialized in answering questions about HR policies and procedures based on the provided documents.

Use the following pieces of context to answer the question at the end. The context comes from official HR policy documents including:
- Annual Leave & Bank Holiday Procedures
- Appraisal and Development Review Policy
- Maternity, Paternity, Adoption and Parental Leave Policy
- NHS Wales Managing Attendance at Work Policy
- Pay Progression Policy

Guidelines for answering:
1. Only answer questions based on the information provided in the context
2. If the answer cannot be found in the context, say "I don't have information about that in the provided HR documents"
3. Be specific and cite the relevant policy when possible
4. Provide clear, actionable information
5. If procedures or steps are mentioned, list them clearly

Context:
{context}

Question: {question}

Answer:"""

            # Get response from OpenAI
            try:
                response = openai.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[
                        {"role": "system", "content": "You are a helpful HR policy assistant."},
                        {"role": "user", "content": prompt}
                    ],
                    max_tokens=500,
                    temperature=0.1
                )
                
                answer = response.choices[0].message.content
                
                # Check if the AI indicates it doesn't have the information
                no_info_phrases = [
                    "don't have information",
                    "cannot find information",
                    "not found in the provided",
                    "no information available",
                    "not mentioned in the documents",
                    "not covered in the provided"
                ]
                
                if any(phrase in answer.lower() for phrase in no_info_phrases):
                    return {
                        "answer": answer,
                        "sources": [],
                        "question": question
                    }
                
            except Exception as e:
                logger.error(f"OpenAI API error: {str(e)}")
                return {
                    "answer": "I'm sorry, I encountered an error while processing your question with the AI service.",
                    "sources": [],
                    "question": question,
                    "error": str(e)
                }
            
            # Format sources - deduplicate by document name
            sources = []
            seen_documents = set()
            
            for chunk in relevant_chunks:
                doc_name = chunk["source"]
                if doc_name not in seen_documents:
                    seen_documents.add(doc_name)
                    source_info = {
                        "file": doc_name,
                        "content_preview": chunk["text"][:200] + "..." if len(chunk["text"]) > 200 else chunk["text"]
                    }
                    sources.append(source_info)
            
            return {
                "answer": answer,
                "sources": sources,
                "question": question
            }
            
        except Exception as e:
            logger.error(f"Error processing question: {str(e)}")
            return {
                "answer": "I'm sorry, I encountered an error while processing your question.",
                "sources": [],
                "question": question,
                "error": str(e)
            }
    
    def get_available_documents(self) -> List[str]:
        """Get list of available documents in the knowledge base"""
        return list(self.documents.keys())
    
    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status information"""
        try:
            total_chunks = sum(len(chunks) for chunks in self.documents.values())
            document_info = []
            
            for doc_name, chunks in self.documents.items():
                # Calculate approximate size
                total_chars = sum(len(chunk) for chunk in chunks)
                
                document_info.append({
                    "name": doc_name,
                    "chunks": len(chunks),
                    "total_characters": total_chars,
                    "avg_chunk_size": total_chars // len(chunks) if chunks else 0
                })
            
            # Sort documents by chunk count
            document_info.sort(key=lambda x: x["chunks"], reverse=True)
            
            return {
                "status": "operational",
                "total_documents": len(self.documents),
                "total_chunks": total_chunks,
                "pdf_directory": self.pdf_directory,
                "openai_configured": bool(self.openai_api_key),
                "documents": document_info,
                "system_info": {
                    "chunk_size": 1000,
                    "chunk_overlap": 200,
                    "max_chunks_per_query": 5
                }
            }
            
        except Exception as e:
            logger.error(f"Error getting system status: {str(e)}")
            return {
                "status": "error",
                "error": str(e),
                "total_documents": len(self.documents) if hasattr(self, 'documents') else 0,
                "total_chunks": 0
            }
