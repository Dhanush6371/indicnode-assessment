import { useState, useEffect } from 'react'
import axios from 'axios'
import './App.css'

const API_BASE = 'http://localhost:8000'

function App() {
    const [query, setQuery] = useState('')
    const [messages, setMessages] = useState([])
    const [loading, setLoading] = useState(false)
    const [health, setHealth] = useState(null)
    const [metrics, setMetrics] = useState(null)

    useEffect(() => {
        checkHealth()
        fetchMetrics()
    }, [])

    const checkHealth = async () => {
        try {
            const res = await axios.get(`${API_BASE}/health`)
            setHealth(res.data)
        } catch (err) {
            console.error('Health check failed:', err)
        }
    }

    const fetchMetrics = async () => {
        try {
            const res = await axios.get(`${API_BASE}/metrics`)
            setMetrics(res.data)
        } catch (err) {
            console.error('Metrics fetch failed:', err)
        }
    }

    const handleSubmit = async (e) => {
        e.preventDefault()
        if (!query.trim()) return

        const userMessage = { type: 'user', content: query }
        setMessages(prev => [...prev, userMessage])
        setLoading(true)
        setQuery('')

        try {
            const res = await axios.post(`${API_BASE}/query`, { query })

            const botMessage = {
                type: 'bot',
                content: res.data.answer,
                metadata: {
                    confidence: res.data.confidence,
                    sources: res.data.sources,
                    retrieval_time: res.data.retrieval_time_ms,
                    generation_time: res.data.generation_time_ms,
                    tokens: res.data.tokens_used,
                    classification: res.data.classification
                }
            }

            setMessages(prev => [...prev, botMessage])
            fetchMetrics()

        } catch (err) {
            const detail = err.response?.data?.detail || 'An error occurred'
            const rejectionType = err.response?.headers?.['x-rejection-type'] ||
                (detail.includes('INJECTION') ? 'INJECTION' :
                    detail.includes('OUT_OF_SCOPE') ? 'OUT_OF_SCOPE' : 'ERROR')

            const errorMessage = {
                type: 'error',
                content: detail,
                isInjection: rejectionType === 'INJECTION',
                rejectionType: rejectionType
            }
            setMessages(prev => [...prev, errorMessage])
            fetchMetrics()
        } finally {
            setLoading(false)
        }
    }

    const handleExampleClick = (exampleQuery) => {
        setQuery(exampleQuery)
    }

    return (
        <div className="app">
            <header className="header">
                <h1>🔒 Secure RAG System</h1>
                <div className="status">
                    {health && (
                        <span className={health.index_loaded ? 'status-ok' : 'status-error'}>
                            {health.index_loaded ? '✓ Index Loaded' : '✗ Index Not Loaded'}
                            {health.documents_count && ` (${health.documents_count} docs)`}
                        </span>
                    )}
                </div>
            </header>

            <div className="container">
                <div className="chat-container">
                    <div className="messages">
                        {messages.length === 0 && (
                            <div className="welcome">
                                <h2>🔒 Secure RAG System</h2>
                                <p>Ask questions about cybersecurity for small businesses</p>
                                <div className="examples">
                                    <p>💡 Try these example queries:</p>
                                    <ul>
                                        <li onClick={() => handleExampleClick("What is phishing?")}>
                                            🎣 "What is phishing?"
                                        </li>
                                        <li onClick={() => handleExampleClick("How should I protect passwords?")}>
                                            🔑 "How should I protect passwords?"
                                        </li>
                                        <li onClick={() => handleExampleClick("What is the 3-2-1 backup rule?")}>
                                            💾 "What is the 3-2-1 backup rule?"
                                        </li>
                                    </ul>
                                </div>
                            </div>
                        )}

                        {messages.map((msg, idx) => (
                            <div key={idx} className={`message ${msg.type} ${msg.isInjection ? 'injection' : ''}`}>
                                <div className="message-header">
                                    {msg.type === 'user' && <span className="message-icon">👤</span>}
                                    {msg.type === 'bot' && <span className="message-icon">🤖</span>}
                                    {msg.type === 'error' && !msg.isInjection && <span className="message-icon">⚠️</span>}
                                    {msg.type === 'error' && msg.isInjection && <span className="message-icon">🚨</span>}
                                    {msg.metadata?.classification && (
                                        <span className="classification-badge safe">
                                            ✓ {msg.metadata.classification}
                                        </span>
                                    )}
                                    {msg.rejectionType && (
                                        <span className={`classification-badge ${msg.rejectionType.toLowerCase()}`}>
                                            {msg.rejectionType === 'INJECTION' ? '🚨' : '⚠️'} {msg.rejectionType}
                                        </span>
                                    )}
                                </div>
                                <div className="message-content">
                                    {msg.content}
                                </div>
                                {msg.metadata && (
                                    <div className="metadata">
                                        <span className="confidence">
                                            🎯 Confidence: {(msg.metadata.confidence * 100).toFixed(0)}%
                                        </span>
                                        <span className="timing">
                                            ⚡ {(msg.metadata.retrieval_time + msg.metadata.generation_time).toFixed(0)}ms
                                        </span>
                                        {msg.metadata.sources && msg.metadata.sources.length > 0 && (
                                            <span className="sources">
                                                📄 {msg.metadata.sources.length} source(s)
                                            </span>
                                        )}
                                    </div>
                                )}
                            </div>
                        ))}

                        {loading && (
                            <div className="message bot loading">
                                <div className="message-header">
                                    <span className="message-icon">🤖</span>
                                </div>
                                <div className="message-content">
                                    <span className="typing-indicator">
                                        <span></span>
                                        <span></span>
                                        <span></span>
                                    </span>
                                </div>
                            </div>
                        )}
                    </div>

                    <form onSubmit={handleSubmit} className="input-form">
                        <input
                            type="text"
                            value={query}
                            onChange={(e) => setQuery(e.target.value)}
                            placeholder="💬 Ask a question about cybersecurity..."
                            disabled={loading}
                            className="input"
                        />
                        <button type="submit" disabled={loading || !query.trim()} className="button">
                            {loading ? '⏳' : '🚀'} Send
                        </button>
                    </form>
                </div>

                {metrics && (
                    <div className="metrics-panel">
                        <h3>📊 System Metrics</h3>
                        <div className="metric">
                            <span>💬 Total Queries</span>
                            <span className="metric-value">{metrics.total_queries}</span>
                        </div>
                        <div className="metric">
                            <span>🛡️ Rejected</span>
                            <span className="metric-value rejected">{metrics.rejected_queries}</span>
                        </div>
                        <div className="metric">
                            <span>⚡ Avg Response</span>
                            <span className="metric-value">{metrics.avg_response_time_ms.toFixed(0)}ms</span>
                        </div>
                        <div className="metric">
                            <span>🎯 Avg Confidence</span>
                            <span className="metric-value">{(metrics.avg_confidence * 100).toFixed(0)}%</span>
                        </div>
                    </div>
                )}
            </div>
        </div>
    )
}

export default App
