# 🤖 RAG-Powered PDF Chatbot

A production-ready intelligent chatbot that uses Retrieval-Augmented Generation (RAG) to answer questions based on your PDF documents. Built with FastAPI, React, and OpenAI, this application enables natural conversations about document content with source citations.

## ✨ Features

- **📄 PDF Document Processing**: Automatically processes PDFs and creates a searchable knowledge base
- **🔍 Intelligent Search**: Uses keyword-based retrieval to find relevant information across documents
- **💬 Natural Conversations**: Clean, intuitive chat interface with markdown support
- **📚 Source Citations**: Every answer includes references to source documents and specific sections
- **⚡ Real-time Responses**: Fast API responses with streaming support
- **🔧 Admin Panel**: Monitor system status and rebuild the knowledge base on demand
- **🎨 Modern UI**: Responsive React frontend with clean design and smooth animations

## 🏗️ Architecture

### Backend (Python/FastAPI)
- **FastAPI** for high-performance API endpoints
- **OpenAI GPT** for natural language understanding and generation
- **PyPDF2** for PDF text extraction
- **Simple RAG implementation** with keyword-based retrieval
- Chunking strategy for optimal context windows

### Frontend (React)
- **React** with hooks for state management
- **Axios** for API communication
- **React Markdown** for formatted responses
- **React Icons** for UI elements
- Responsive design with CSS

## 🚀 Getting Started

### Prerequisites

- **Python 3.8+**
- **Node.js 16+**
- **OpenAI API Key** ([Get one here](https://platform.openai.com/api-keys))

### Installation

#### Quick Setup (Recommended)

Run the automated setup script:

```bash
chmod +x setup.sh
./setup.sh
```

This will:
- Create a Python virtual environment
- Install all Python dependencies
- Install all Node.js dependencies
- Create a template `.env` file

#### Manual Setup

**Backend Setup:**
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

**Frontend Setup:**
```bash
cd frontend
npm install
```

### Configuration

1. Create a `.env` file in the `backend` directory:
```env
OPENAI_API_KEY=your_openai_api_key_here
```

2. Add your PDF documents to the `data/pdfs/` directory

### Running the Application

#### Quick Start

```bash
chmod +x start.sh
./start.sh
```

This starts both backend and frontend servers simultaneously.

#### Manual Start

**Start Backend (Terminal 1):**
```bash
cd backend
source venv/bin/activate  # On Windows: venv\Scripts\activate
python main.py
```
Backend runs on `http://localhost:8000`

**Start Frontend (Terminal 2):**
```bash
cd frontend
npm start
```
Frontend runs on `http://localhost:3000`

## 📖 Usage

### For Users

1. **Upload PDFs**: Place your PDF documents in the `data/pdfs/` directory
2. **Start the Application**: The chatbot automatically processes your documents
3. **Ask Questions**: Type your questions in the chat interface
4. **View Sources**: Click on source references to see where answers came from

### Example Questions
- "What are the main topics covered in these documents?"
- "Can you summarize the key points about [topic]?"
- "What does the document say about [specific subject]?"

### For Developers

#### API Endpoints

**Health Check:**
```bash
GET /health
# Returns chatbot initialization status
```

**Get Available Documents:**
```bash
GET /documents
# Returns list of processed PDF files
```

**Ask a Question:**
```bash
POST /ask
Content-Type: application/json

{
  "question": "Your question here"
}
```

**Admin Status:**
```bash
GET /admin/status
# Returns system statistics and document info
```

**Rebuild Knowledge Base:**
```bash
POST /admin/rebuild
# Reprocesses all PDFs and rebuilds the database
```

## 🛠️ Technology Stack

### Backend
| Technology | Purpose |
|------------|---------|
| FastAPI | High-performance API framework |
| OpenAI API | Language model for responses |
| PyPDF2 | PDF text extraction |
| Uvicorn | ASGI server |
| python-dotenv | Environment variable management |

### Frontend
| Technology | Purpose |
|------------|---------|
| React | UI framework |
| Axios | HTTP client |
| React Markdown | Markdown rendering |
| React Icons | Icon library |

## 📁 Project Structure

```
CHATBOT/
├── backend/
│   ├── main.py              # FastAPI application and endpoints
│   ├── simple_rag.py        # RAG implementation with keyword search
│   ├── rag_chatbot.py       # Alternative RAG with LangChain
│   ├── requirements.txt     # Python dependencies
│   └── .env                 # Environment variables (create this)
├── frontend/
│   ├── src/
│   │   ├── App.js          # Main React component
│   │   ├── index.js        # React entry point
│   │   └── index.css       # Styling
│   ├── public/
│   │   └── index.html      # HTML template
│   └── package.json        # Node dependencies
├── data/
│   └── pdfs/               # Place your PDF files here
├── setup.sh                # Automated setup script
├── start.sh                # Start both servers script
└── README.md              # This file
```

## 🔧 Configuration Options

### Chunking Strategy
Modify in `simple_rag.py`:
```python
def chunk_text(self, text: str, chunk_size: int = 1000, overlap: int = 200)
```

### Number of Retrieved Chunks
Modify in `simple_rag.py`:
```python
def _find_relevant_chunks(self, question: str, max_chunks: int = 6)
```

### API Configuration
Modify in `frontend/src/App.js`:
```javascript
const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';
```

## 🧪 Development

### Running Tests
```bash
# Backend tests
cd backend
pytest

# Frontend tests
cd frontend
npm test
```

### Code Formatting
```bash
# Backend
black backend/

# Frontend
cd frontend
npm run format
```

## 🐛 Troubleshooting

### Common Issues

**Backend won't start:**
- Verify OpenAI API key is set in `.env`
- Check Python version: `python3 --version`
- Ensure virtual environment is activated

**No PDFs found:**
- Verify PDFs are in `data/pdfs/` directory
- Check file permissions

**Frontend can't connect to backend:**
- Ensure backend is running on port 8000
- Check CORS settings in `main.py`
- Verify proxy settings in `package.json`

**Out of OpenAI Credits:**
- Check your OpenAI account billing
- Monitor usage in OpenAI dashboard

## 🔐 Security Considerations

- **Never commit `.env` files** - Add to `.gitignore`
- **Protect your OpenAI API key** - Use environment variables
- **Review PDFs before uploading** - Ensure no sensitive data in public repos
- **Rate limiting** - Consider implementing API rate limits for production
- **Input validation** - Validate user inputs on backend

## 📊 Performance Tips

1. **Optimize chunk size** based on your document type
2. **Increase max_chunks** for more comprehensive answers (uses more tokens)
3. **Use smaller models** (e.g., gpt-3.5-turbo) for cost savings
4. **Implement caching** for frequently asked questions
5. **Add pagination** for large document sets

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Development Guidelines
- Follow PEP 8 for Python code
- Use ESLint rules for JavaScript
- Add comments for complex logic
- Update README for new features

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

## 🙏 Acknowledgments

- Built with [OpenAI GPT](https://openai.com/)
- Inspired by modern RAG architectures
- UI design influenced by contemporary chat interfaces

## 📧 Support

For questions or issues:
- Open an issue on GitHub
- Check existing issues for solutions
- Review the troubleshooting section

## 🗺️ Roadmap

Future enhancements:
- [ ] Support for multiple document formats (DOCX, TXT, MD)
- [ ] Vector database integration (Pinecone, Weaviate)
- [ ] User authentication and sessions
- [ ] Conversation history persistence
- [ ] Multi-language support
- [ ] Docker containerization
- [ ] Cloud deployment guides (AWS, Azure, GCP)
- [ ] Batch document upload via UI
- [ ] Advanced search filters
- [ ] Export conversation history

## 💡 Use Cases

- **HR Policy Assistant**: Answer employee questions about company policies
- **Technical Documentation**: Help developers find API documentation
- **Legal Document Analysis**: Query contracts and legal documents
- **Educational Content**: Create study aids from textbooks
- **Research Papers**: Navigate academic literature
- **Customer Support**: Provide instant answers from knowledge bases

---

**Built with ❤️ using FastAPI, React, and OpenAI**
