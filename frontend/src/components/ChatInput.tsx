import { Send } from 'lucide-react'
import SuggestedQuestions from './SuggestedQuestions'

interface ChatInputProps {
    question: string
    setQuestion: (value: string) => void
    onSubmit: () => void
    isLoading: boolean
}

function ChatInput({
    question,
    setQuestion,
    onSubmit,
    isLoading,
}: ChatInputProps) {
    const handleKeyDown = (
        event: React.KeyboardEvent<HTMLTextAreaElement>,
    ) => {
        if (event.key === 'Enter' && !event.shiftKey) {
            event.preventDefault()
            onSubmit()
        }
    }

    return (
        <section className="pb-6">
            {/* Suggested Questions */}
            <SuggestedQuestions onSelect={setQuestion} />

            {/* Message Input */}
            <div className="bg-[#FFFCF7] border border-[#EAE3D8] rounded-xl p-2 flex items-end gap-2 focus-within:border-blue-400 focus-within:ring-2 focus-within:ring-blue-50 transition-all">
                <textarea
                    value={question}
                    onChange={(event) => setQuestion(event.target.value)}
                    onKeyDown={handleKeyDown}
                    placeholder="Ask your question..."
                    rows={1}
                    disabled={isLoading}
                    className="flex-1 resize-none outline-none text-sm text-slate-700 placeholder:text-slate-400 px-3 py-2.5 max-h-28 bg-transparent disabled:opacity-60"
                />

                <button
                    onClick={onSubmit}
                    disabled={!question.trim() || isLoading}
                    aria-label="Send message"
                    className="w-10 h-10 rounded-lg bg-blue-600 text-white flex items-center justify-center hover:bg-blue-700 disabled:opacity-40 transition-colors"
                >
                    <Send size={17} />
                </button>
            </div>

            <p className="text-center text-xs text-slate-400 mt-3">
                AI-generated responses may require verification.
            </p>
        </section>
    )
}

export default ChatInput