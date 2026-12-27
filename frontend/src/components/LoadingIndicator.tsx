import { Bot } from 'lucide-react'

function LoadingIndicator() {
    return (
        <div className="flex items-center gap-3">
            <div className="w-8 h-8 shrink-0 rounded-full bg-blue-50 flex items-center justify-center">
                <Bot size={17} className="text-blue-600" />
            </div>

            <div className="bg-[#FFFCF7] border border-[#EAE3D8] rounded-2xl px-4 py-3">
                <p className="text-sm text-slate-500">
                    FinBase Assistant is thinking...
                </p>
            </div>
        </div>
    )
}

export default LoadingIndicator