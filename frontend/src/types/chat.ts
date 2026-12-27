export interface Source {
    evidence_id: string
    source: string
    page: number
    section?: string | null
    chunk_type?: string
}

export interface ChatMessage {
    role: 'user' | 'assistant'
    content: string
    sources?: Source[]
    abstained?: boolean
}