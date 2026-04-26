import { useState, useEffect, useRef } from 'react'
import './App.css'

interface Message {
  role: string
  content: string
  timestamp: string
}

interface ChatResponse {
  response: string
  timestamp: string
}

const API_URL = import.meta.env.VITE_API_URL || '/api'

function App() {
  const [messages, setMessages] = useState<Message[]>([])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const messagesEndRef = useRef<HTMLDivElement>(null)

  // Load conversation history on mount
  useEffect(() => {
    fetchHistory()
  }, [])

  // Auto-scroll to bottom when messages change
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const fetchHistory = async () => {
    try {
      const response = await fetch(`${API_URL}/history`)
      const history = await response.json()
      setMessages(history)
    } catch (error) {
      console.error('Failed to load history:', error)
    }
  }

  const clearHistory = async () => {
    try {
      await fetch(`${API_URL}/history`, { method: 'DELETE' })
      setMessages([])
    } catch (error) {
      console.error('Failed to clear history:', error)
    }
  }

  const sendMessage = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!input.trim() || isLoading) return

    const userMessage: Message = {
      role: 'user',
      content: input,
      timestamp: new Date().toISOString()
    }

    setMessages(prev => [...prev, userMessage])
    setInput('')
    setIsLoading(true)

    try {
      const response = await fetch(`${API_URL}/chat`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ message: input })
      })

      if (!response.ok) throw new Error('Failed to send message')

      const data: ChatResponse = await response.json()

      const aiMessage: Message = {
        role: 'model',
        content: data.response,
        timestamp: data.timestamp
      }

      setMessages(prev => [...prev, aiMessage])
    } catch (error) {
      console.error('Failed to send message:', error)
      setMessages(prev => [...prev.slice(0, -1)]) // Remove user message on error
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="app">
      <header className="header">
        <h1>Vertex AI Chatbot</h1>
        <button onClick={clearHistory} className="clear-btn">
          Clear History
        </button>
      </header>

      <div className="messages-container">
        {messages.length === 0 && (
          <div className="empty-state">
            <p>No messages yet. Start a conversation!</p>
          </div>
        )}
        {messages.map((message, index) => (
          <div key={index} className={`message ${message.role}`}>
            <div className="message-content">
              <div className="message-role">{message.role === 'user' ? 'You' : 'AI'}</div>
              <div className="message-text">{message.content}</div>
            </div>
          </div>
        ))}
        {isLoading && (
          <div className="message model">
            <div className="message-content">
              <div className="message-role">AI</div>
              <div className="message-text typing">Thinking...</div>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>

      <form onSubmit={sendMessage} className="input-form">
        <input
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          placeholder="Type your message..."
          disabled={isLoading}
          className="input-field"
        />
        <button type="submit" disabled={isLoading || !input.trim()} className="send-btn">
          Send
        </button>
      </form>
    </div>
  )
}

export default App
