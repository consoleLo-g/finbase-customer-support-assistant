
import { Bot, User } from 'lucide-react'
import ReactMarkdown from 'react-markdown'
import remarkGfm from 'remark-gfm'

import type { ChatMessage as ChatMessageType } from '../types/chat'
import SourceReferences from './SourceReferences'

interface ChatMessageProps {
    message: ChatMessageType
}

function ChatMessage({ message }: ChatMessageProps) {
    const isUser = message.role === 'user'

    // Handle escaped Markdown characters returned by the LLM.
    const markdownContent = message.content.replace(/\\([*_])/g, '$1')

    return (
        <div
            className={`flex gap-3 ${isUser ? 'justify-end' : 'justify-start'
                }`}
        >
            {!isUser && (
                <div className="w-8 h-8 shrink-0 rounded-full bg-blue-50 flex items-center justify-center">
                    <Bot size={17} className="text-blue-600" />
                </div>
            )}

            <div className="max-w-[85%] min-w-0">
                <div
                    className={`px-4 py-3 rounded-2xl ${isUser
                            ? 'bg-blue-600 text-white rounded-tr-sm'
                            : 'bg-[#FFFCF7] border border-[#EAE3D8] text-slate-700 rounded-tl-sm'
                        }`}
                >
                    {isUser ? (
                        <p className="text-sm leading-relaxed whitespace-pre-wrap">
                            {message.content}
                        </p>
                    ) : (
                        <div className="text-sm leading-relaxed space-y-3 break-words">
                            <ReactMarkdown
                                remarkPlugins={[remarkGfm]}
                                components={{
                                    h1: ({ ...props }) => (
                                        <h1
                                            className="text-lg font-semibold text-slate-800"
                                            {...props}
                                        />
                                    ),
                                    h2: ({ ...props }) => (
                                        <h2
                                            className="text-base font-semibold text-slate-800"
                                            {...props}
                                        />
                                    ),
                                    h3: ({ ...props }) => (
                                        <h3
                                            className="text-sm font-semibold text-slate-800"
                                            {...props}
                                        />
                                    ),
                                    p: ({ ...props }) => (
                                        <p className="leading-relaxed" {...props} />
                                    ),
                                    strong: ({ ...props }) => (
                                        <strong
                                            className="font-semibold text-slate-800"
                                            {...props}
                                        />
                                    ),
                                    ul: ({ ...props }) => (
                                        <ul
                                            className="list-disc pl-5 space-y-2"
                                            {...props}
                                        />
                                    ),
                                    ol: ({ ...props }) => (
                                        <ol
                                            className="list-decimal pl-5 space-y-2"
                                            {...props}
                                        />
                                    ),
                                    li: ({ ...props }) => (
                                        <li className="pl-1" {...props} />
                                    ),
                                    table: ({ ...props }) => (
                                        <table
                                            className="w-full border-collapse text-sm"
                                            {...props}
                                        />
                                    ),
                                    th: ({ ...props }) => (
                                        <th
                                            className="border border-[#EAE3D8] bg-[#F7F4EE] px-3 py-2 text-left font-semibold"
                                            {...props}
                                        />
                                    ),
                                    td: ({ ...props }) => (
                                        <td
                                            className="border border-[#EAE3D8] px-3 py-2"
                                            {...props}
                                        />
                                    ),
                                }}
                            >
                                {markdownContent}
                            </ReactMarkdown>
                        </div>
                    )}
                </div>

                {!isUser && message.sources && (
                    <SourceReferences sources={message.sources} />
                )}

                {!isUser && message.abstained && (
                    <p className="text-xs text-amber-700 mt-2">
                        I couldn't find sufficient information in the available FinBase
                        policy documents to answer this reliably.
                    </p>
                )}
            </div>

            {isUser && (
                <div className="w-8 h-8 shrink-0 rounded-full bg-slate-200 flex items-center justify-center">
                    <User size={16} className="text-slate-600" />
                </div>
            )}
        </div>
    )
}

export default ChatMessage
