import os
import logging
from typing import List, Dict, Any
from pathlib import Path
import PyPDF2
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings, OpenAI
from langchain_community.vectorstores import Chroma
from langchain.chains import RetrievalQA
from langchain_community.document_loaders import PyPDFLoader
from langchain_core.documents import Document
from langchain_core.prompts import PromptTemplate
import chromadb

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PDFProcessor:
    def __init__(self):
        self.text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200,
            length_function=len,
        )
    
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
    
    def process_pdf_directory(self, pdf_directory: str) -> List[Document]:
        """Process all PDFs in a directory and return document chunks"""
        documents = []
        pdf_path = Path(pdf_directory)
        
        for pdf_file in pdf_path.glob("*.pdf"):
            logger.info(f"Processing {pdf_file.name}")
            text = self.extract_text_from_pdf(str(pdf_file))
            
            if text.strip():
                # Create chunks from the text
                chunks = self.text_splitter.split_text(text)
                
                # Create Document objects with metadata
                for i, chunk in enumerate(chunks):
                    doc = Document(
                        page_content=chunk,
                        metadata={
                            "source": pdf_file.name,
                            "chunk_id": i,
                            "file_path": str(pdf_file)
                        }
                    )
                    documents.append(doc)
        
        logger.info(f"Processed {len(documents)} document chunks from {len(list(pdf_path.glob('*.pdf')))} PDFs")
        return documents

class RAGChatbot:
    def __init__(self, openai_api_key: str, pdf_directory: str):
        self.openai_api_key = openai_api_key
        self.pdf_directory = pdf_directory
        self.embeddings = None
        self.vectorstore = None
        self.qa_chain = None
        self.pdf_processor = PDFProcessor()
        
        # Initialize the system
        self._initialize_vectorstore()
        self._initialize_qa_chain()
    
    def _initialize_vectorstore(self):
        """Initialize the vector store with PDF documents"""
        try:
            # Process PDFs
            documents = self.pdf_processor.process_pdf_directory(self.pdf_directory)
            
            if not documents:
                logger.error("No documents found to process")
                return
            
            # Initialize embeddings
            self.embeddings = OpenAIEmbeddings(openai_api_key=self.openai_api_key)
            
            # Create vector store
            self.vectorstore = Chroma.from_documents(
                documents=documents,
                embedding=self.embeddings,
                persist_directory="./chroma_db"
            )
            
            # Persist the vector store
            self.vectorstore.persist()
            
            logger.info(f"Vector store initialized with {len(documents)} documents")
            
        except Exception as e:
            logger.error(f"Error initializing vector store: {str(e)}")
            raise
    
    def _initialize_qa_chain(self):
        """Initialize the QA chain"""
        try:
            if not self.vectorstore:
                raise ValueError("Vector store not initialized")
            
            # Initialize the LLM
            llm = OpenAI(
                openai_api_key=self.openai_api_key,
                temperature=0.1,
                model_name="gpt-3.5-turbo-instruct"
            )
            
            # Create retriever
            retriever = self.vectorstore.as_retriever(
                search_type="similarity",
                search_kwargs={"k": 4}
            )
            
            # Create QA chain
            self.qa_chain = RetrievalQA.from_chain_type(
                llm=llm,
                chain_type="stuff",
                retriever=retriever,
                return_source_documents=True,
                chain_type_kwargs={
                    "prompt": self._create_prompt_template()
                }
            )
            
            logger.info("QA chain initialized successfully")
            
        except Exception as e:
            logger.error(f"Error initializing QA chain: {str(e)}")
            raise
    
    def _create_prompt_template(self):
        """Create a custom prompt template for the QA chain"""
        
        template = """You are an AI assistant specialized in answering questions about HR policies and procedures based on the provided documents. 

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

Context: {context}

Question: {question}

Answer: """
        
        return PromptTemplate(
            template=template,
            input_variables=["context", "question"]
        )
    
    def ask_question(self, question: str) -> Dict[str, Any]:
        """Ask a question and get an answer with sources"""
        try:
            if not self.qa_chain:
                raise ValueError("QA chain not initialized")
            
            # Get answer
            result = self.qa_chain({"query": question})
            
            # Format sources
            sources = []
            for doc in result.get("source_documents", []):
                source_info = {
                    "file": doc.metadata.get("source", "Unknown"),
                    "content_preview": doc.page_content[:200] + "..." if len(doc.page_content) > 200 else doc.page_content
                }
                sources.append(source_info)
            
            return {
                "answer": result["result"],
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
        pdf_path = Path(self.pdf_directory)
        return [pdf_file.name for pdf_file in pdf_path.glob("*.pdf")]
