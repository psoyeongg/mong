'use client'

import type { JournalEntry } from '@/stores/dreamStore'

const fortuneColors = {
  대길: 'text-gold border-gold/30',
  길: 'text-gold-light border-gold/20',
  평: 'text-earth-light border-earth/30',
  흉: 'text-crimson-light border-crimson/20',
  대흉: 'text-crimson border-crimson/30',
}

interface DreamCardProps {
  entry: JournalEntry
  onDelete: (id: string) => void
}

export default function DreamCard({ entry, onDelete }: DreamCardProps) {
  const fortune = entry.result?.fortune || '평'
  const colorClass = fortuneColors[fortune as keyof typeof fortuneColors] || fortuneColors['평']
  const date = new Date(entry.createdAt).toLocaleDateString('ko-KR', {
    year: 'numeric', month: 'long', day: 'numeric'
  })

  return (
    <div className="p-5 border border-gold/15 rounded-sm hover:border-gold/30 transition-all duration-300 group result-card-bg">
      <div className="flex items-start justify-between gap-4 mb-3">
        <div className="flex items-center gap-3">
          <span className={`px-2.5 py-1 border rounded-sm text-xs font-serif-kr ${colorClass}`}>
            {fortune}
          </span>
          <span className="text-earth text-xs">{date}</span>
        </div>
        <button
          onClick={() => onDelete(entry.id)}
          className="text-earth/40 hover:text-crimson transition-colors text-xs opacity-0 group-hover:opacity-100"
        >
          삭제
        </button>
      </div>

      <p className="text-hanji-dark text-sm leading-relaxed line-clamp-2 mb-3">
        {entry.dreamText}
      </p>

      {entry.result?.fortuneSummary && (
        <p className="text-earth-light text-xs border-t border-gold/10 pt-3 leading-relaxed">
          {entry.result.fortuneSummary}
        </p>
      )}
    </div>
  )
}
