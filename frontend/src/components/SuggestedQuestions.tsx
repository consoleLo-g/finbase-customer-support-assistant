import { topics } from '../data/topics'

interface SuggestedQuestionsProps {
    onSelect: (question: string) => void
}

function SuggestedQuestions({ onSelect }: SuggestedQuestionsProps) {
    return (
        <div className="mb-3">
            <p className="text-xs font-medium text-slate-500 mb-2">
                Quick questions
            </p>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                {topics.map((topic) => {
                    const Icon = topic.icon

                    return (
                        <button
                            key={topic.title}
                            onClick={() => onSelect(topic.question)}
                            className="flex items-center justify-center gap-2 px-3 py-3 rounded-xl border border-[#EAE3D8] bg-[#FFFCF7] text-slate-600 hover:text-blue-700 hover:border-blue-300 hover:bg-[#F0F4FA] transition-all"
                        >
                            <Icon size={16} />

                            <span className="text-xs font-medium whitespace-nowrap">
                                {topic.title}
                            </span>
                        </button>
                    )
                })}
            </div>
        </div>
    )
}

export default SuggestedQuestions