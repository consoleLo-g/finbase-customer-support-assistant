
import { useState, useEffect, useRef } from 'react'

import Header from './components/Header'
import ChatMessage from './components/ChatMessage'
import LoadingIndicator from './components/LoadingIndicator'
import ErrorMessage from './components/ErrorMessage'
import ChatInput from './components/ChatInput'

import type { ChatMessage as ChatMessageType } from './types/chat'

const API_URL = import.meta.env.VITE_API_BASE_URL

function App() {
  const [question, setQuestion] = useState('')
  const [messages, setMessages] = useState<ChatMessageType[]>([])
  const [conversationId, setConversationId] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState('')

  const chatEndRef = useRef<HTMLDivElement>(null)

  // Automatically scroll to the latest message.
  useEffect(() => {
    chatEndRef.current?.scrollIntoView({
      behavior: 'smooth',
      block: 'end',
    })
  }, [messages, isLoading, error])

  const handleSubmit = async () => {
    const trimmedQuestion = question.trim()

    if (!trimmedQuestion || isLoading) return

    if (!API_URL) {
      setError('API URL is not configured. Please check your frontend .env file.')
      return
    }

    setQuestion('')
    setError('')

    setMessages((previous) => [
      ...previous,
      { role: 'user', content: trimmedQuestion },
    ])

    setIsLoading(true)

    try {
      const response = await fetch(`${API_URL}/api/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          question: trimmedQuestion,
          ...(conversationId && {
            conversation_id: conversationId,
          }),
        }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(
          data.detail || data.answer || 'Unable to process your question.',
        )
      }

      if (!data.success) {
        throw new Error(data.answer || 'Something went wrong.')
      }

      if (data.conversation_id) {
        setConversationId(data.conversation_id)
      }

      setMessages((previous) => [
        ...previous,
        {
          role: 'assistant',
          content: data.answer,
          sources: data.sources || [],
          abstained: data.abstained,
        },
      ])
    } catch (err) {
      const errorMessage =
        err instanceof Error
          ? err.message
          : 'Unable to connect to the server. Please try again.'

      setError(errorMessage)
    } finally {
      setIsLoading(false)
    }
  }

  const hasStarted = messages.length > 0

  return (
    <div className="h-screen overflow-hidden bg-[#F7F4EE] flex flex-col">
      {/* Fixed Header */}
      <div className="shrink-0">
        <Header />
      </div>

      {/* Main Chat Layout */}
      <main className="flex-1 min-h-0 w-full max-w-3xl mx-auto px-5 flex flex-col">

        {/* Page Title */}
        <section className="shrink-0 text-center pt-8 pb-5">
          <h1 className="text-2xl sm:text-3xl font-semibold tracking-tight text-slate-800">
            FinBase AI Customer Support Assistant
          </h1>

          <p className="text-sm text-slate-500 mt-2">
            Your financial queries, answered intelligently.
          </p>
        </section>

        {/* Scrollable Conversation Area */}
        <section className="chat-scrollbar flex-1 min-h-0 overflow-y-auto py-4 space-y-5">
          {!hasStarted && !isLoading ? (
            <div className="h-full flex items-center justify-center">
              <div className="text-center">
                <div className="w-12 h-12 rounded-2xl bg-blue-50 flex items-center justify-center mx-auto mb-3">
                  <span className="text-2xl text-blue-600">✦</span>
                </div>

                <p className="text-sm text-slate-400">
                  Your conversation will appear here
                </p>
              </div>
            </div>
          ) : (
            <>
              {messages.map((message, index) => (
                <ChatMessage
                  key={index}
                  message={message}
                />
              ))}

              {isLoading && <LoadingIndicator />}

              {error && <ErrorMessage message={error} />}
            </>
          )}

          <div ref={chatEndRef} />
        </section>

        {/* Fixed Bottom Input Area */}
        <div className="shrink-0 pt-3">
          <ChatInput
            question={question}
            setQuestion={setQuestion}
            onSubmit={handleSubmit}
            isLoading={isLoading}
          />
        </div>
      </main>
    </div>
  )
}

export default App
