import React, { useState, useEffect, useRef } from 'react';
import axios from 'axios';
import ReactMarkdown from 'react-markdown';
import { IoSend, IoDocumentText, IoChevronDown, IoChevronUp, IoSettings, IoClose, IoRefresh, IoInformationCircle } from 'react-icons/io5';
import './index.css';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000';

function App() {
  const [messages, setMessages] = useState([]);
  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [error, setError] = useState(null);
  const [expandedSources, setExpandedSources] = useState(new Set());
  const [showAdmin, setShowAdmin] = useState(false);
  const [adminData, setAdminData] = useState(null);
  const [isLoadingAdmin, setIsLoadingAdmin] = useState(false);
  const [isRebuilding, setIsRebuilding] = useState(false);
  const messagesEndRef = useRef(null);

  const exampleQuestions = [
    "What is the annual leave policy?",
    "How do I request maternity leave?",
    "What are the pay progression criteria?"
  ];

  useEffect(() => {
    // Add welcome message
    setMessages([{
      type: 'assistant',
      content: 'Hello! I\'m your NHS Wales HR Policy Assistant. I can help you with questions about HR policies including annual leave, maternity/paternity leave, pay progression, appraisals, and attendance management. What would you like to know?',
      sources: []
    }]);
  }, []);

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  const sendMessage = async (question = inputValue) => {
    if (!question.trim()) return;

    const userMessage = { type: 'user', content: question };
    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);
    setError(null);

    try {
      const response = await axios.post(`${API_BASE_URL}/ask`, {
        question: question
      });

      const assistantMessage = {
        type: 'assistant',
        content: response.data.answer,
        sources: response.data.sources || []
      };

      setMessages(prev => [...prev, assistantMessage]);
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMessage = {
        type: 'assistant',
        content: 'I apologize, but I encountered an error while processing your question. Please make sure the backend service is running and try again.',
        sources: []
      };
      setMessages(prev => [...prev, errorMessage]);
      setError(error.response?.data?.detail || 'Failed to get response from server');
    } finally {
      setIsLoading(false);
    }
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    sendMessage();
  };

  const handleExampleClick = (question) => {
    setInputValue(question);
    sendMessage(question);
  };

  const toggleSources = (messageIndex) => {
    const newExpandedSources = new Set(expandedSources);
    if (newExpandedSources.has(messageIndex)) {
      newExpandedSources.delete(messageIndex);
    } else {
      newExpandedSources.add(messageIndex);
    }
    setExpandedSources(newExpandedSources);
  };

  const fetchAdminData = async () => {
    setIsLoadingAdmin(true);
    try {
      const response = await axios.get(`${API_BASE_URL}/admin/status`);
      setAdminData(response.data);
    } catch (error) {
      console.error('Error fetching admin data:', error);
      setError('Failed to fetch admin data');
    } finally {
      setIsLoadingAdmin(false);
    }
  };

  const handleAdminToggle = () => {
    console.log('Admin button clicked!', showAdmin);
    if (!showAdmin) {
      fetchAdminData();
    }
    setShowAdmin(!showAdmin);
  };

  const handleRebuildDatabase = async () => {
    if (!window.confirm('Are you sure you want to rebuild the database? This will reprocess all PDFs.')) {
      return;
    }
    
    setIsRebuilding(true);
    try {
      await axios.post(`${API_BASE_URL}/admin/rebuild`);
      alert('Database rebuilt successfully!');
      // Refresh admin data
      fetchAdminData();
    } catch (error) {
      console.error('Error rebuilding database:', error);
      setError('Failed to rebuild database');
    } finally {
      setIsRebuilding(false);
    }
  };

  return (
    <div className="App">
      <div className="chat-container">
        <div className="header">
          <div className="header-content">
            <h1><IoDocumentText /> NHS Wales HR Policy Assistant</h1>
            <p>Ask me anything about NHS Wales HR policies and procedures</p>
          </div>
          <button className="admin-button" onClick={handleAdminToggle} title="Admin Panel">
            <IoSettings />
            <span style={{marginLeft: '5px', fontSize: '0.8rem'}}>Admin</span>
          </button>
        </div>

        {error && (
          <div className="error-message">
            <strong>Error:</strong> {error}
          </div>
        )}

        {messages.length === 1 && (
          <div className="example-questions">
            <h3>Try asking:</h3>
            <div className="example-questions-grid">
              {exampleQuestions.map((question, index) => (
                <div
                  key={index}
                  className="example-question"
                  onClick={() => handleExampleClick(question)}
                >
                  {question}
                </div>
              ))}
            </div>
          </div>
        )}

        <div className="messages-container">
          {messages.map((message, index) => (
            <div key={index} className={`message ${message.type}`}>
              <div className="message-content">
                <ReactMarkdown>{message.content}</ReactMarkdown>
              </div>
              {message.sources && message.sources.length > 0 && (
                <div className="sources-section">
                  <button 
                    className="sources-toggle"
                    onClick={() => toggleSources(index)}
                  >
                    <span>View Sources ({message.sources.length})</span>
                    {expandedSources.has(index) ? <IoChevronUp /> : <IoChevronDown />}
                  </button>
                  {expandedSources.has(index) && (
                    <div className="sources">
                      {message.sources.map((source, idx) => (
                        <div key={idx} className="source-item">
                          <strong>
                            <a 
                              href={`http://localhost:8000/pdfs/${encodeURIComponent(source.file)}`}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="pdf-link"
                            >
                              {source.file}
                            </a>
                          </strong>
                          <div>{source.content_preview}</div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          ))}
          {isLoading && (
            <div className="loading">
              <div className="loading-spinner"></div>
              Processing your question...
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        <form onSubmit={handleSubmit} className="input-container">
          <input
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            placeholder="Ask a question about HR policies..."
            className="input-field"
            disabled={isLoading}
          />
          <button
            type="submit"
            disabled={isLoading || !inputValue.trim()}
            className="send-button"
          >
            <IoSend /> Send
          </button>
        </form>
      </div>
      
      {/* Admin Modal */}
      {showAdmin && (
        <div className="admin-modal-overlay" onClick={handleAdminToggle}>
          <div className="admin-modal" onClick={(e) => e.stopPropagation()}>
            <div className="admin-modal-header">
              <h2><IoInformationCircle /> RAG System Status</h2>
              <button className="admin-close-button" onClick={handleAdminToggle}>
                <IoClose />
              </button>
            </div>
            
            <div className="admin-modal-content">
              {isLoadingAdmin ? (
                <div className="loading">
                  <div className="loading-spinner"></div>
                  Loading system status...
                </div>
              ) : adminData ? (
                <div className="admin-status">
                  <div className="admin-section">
                    <h3>System Overview</h3>
                    <div className="admin-stats">
                      <div className="stat-item">
                        <span className="stat-label">Status:</span>
                        <span className={`stat-value status-${adminData.status}`}>
                          {adminData.status.toUpperCase()}
                        </span>
                      </div>
                      <div className="stat-item">
                        <span className="stat-label">Total Documents:</span>
                        <span className="stat-value">{adminData.total_documents}</span>
                      </div>
                      <div className="stat-item">
                        <span className="stat-label">Total Chunks:</span>
                        <span className="stat-value">{adminData.total_chunks}</span>
                      </div>
                      <div className="stat-item">
                        <span className="stat-label">OpenAI Configured:</span>
                        <span className={`stat-value ${adminData.openai_configured ? 'status-operational' : 'status-error'}`}>
                          {adminData.openai_configured ? 'Yes' : 'No'}
                        </span>
                      </div>
                    </div>
                  </div>
                  
                  <div className="admin-section">
                    <h3>System Configuration</h3>
                    <div className="admin-config">
                      <div className="config-item">
                        <span>Chunk Size: {adminData.system_info?.chunk_size || 'N/A'}</span>
                      </div>
                      <div className="config-item">
                        <span>Chunk Overlap: {adminData.system_info?.chunk_overlap || 'N/A'}</span>
                      </div>
                      <div className="config-item">
                        <span>Max Chunks per Query: {adminData.system_info?.max_chunks_per_query || 'N/A'}</span>
                      </div>
                    </div>
                  </div>
                  
                  <div className="admin-section">
                    <h3>Documents</h3>
                    <div className="documents-table">
                      {adminData.documents && adminData.documents.map((doc, index) => (
                        <div key={index} className="document-row">
                          <div className="document-name">{doc.name}</div>
                          <div className="document-stats">
                            <span>{doc.chunks} chunks</span>
                            <span>{Math.round(doc.total_characters / 1000)}k chars</span>
                            <span>~{doc.avg_chunk_size} avg</span>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                  
                  <div className="admin-actions">
                    <button 
                      className="rebuild-button"
                      onClick={handleRebuildDatabase}
                      disabled={isRebuilding}
                    >
                      <IoRefresh /> 
                      {isRebuilding ? 'Rebuilding...' : 'Rebuild Database'}
                    </button>
                  </div>
                </div>
              ) : (
                <div>Failed to load admin data</div>
              )}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
