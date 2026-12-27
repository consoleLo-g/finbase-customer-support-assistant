import type { Source } from '../types/chat'

interface SourceReferencesProps {
    sources: Source[]
}

function SourceReferences({ sources }: SourceReferencesProps) {
    if (sources.length === 0) return null

    return (
        <div className="mt-3">
            <p className="text-xs font-medium text-slate-500 mb-2">
                Sources
            </p>

            <div className="flex flex-wrap gap-2">
                {sources.map((source, index) => (
                    <div
                        key={`${source.evidence_id}-${index}`}
                        className="bg-[#FFFCF7] border border-[#EAE3D8] rounded-lg px-3 py-2"
                    >
                        <p className="text-xs font-medium text-slate-700">
                            {source.evidence_id} · {source.source}
                        </p>

                        <p className="text-xs text-slate-500 mt-1">
                            Page {source.page}
                            {source.section ? ` · ${source.section}` : ''}
                        </p>
                    </div>
                ))}
            </div>
        </div>
    )
}

export default SourceReferences