import { Bot } from 'lucide-react'

function Header() {
    return (
        <header className="bg-[#FFFCF7] border-b border-[#EAE3D8]">
            <div className="max-w-5xl mx-auto px-5 h-16 flex items-center justify-between">
                <div className="flex items-center gap-2.5">
                    <div className="w-9 h-9 rounded-lg bg-blue-600 flex items-center justify-center">
                        <Bot size={21} className="text-white" />
                    </div>

                    <span className="font-semibold text-slate-800">
                        FinBase Support
                    </span>
                </div>
            </div>
        </header>
    )
}

export default Header