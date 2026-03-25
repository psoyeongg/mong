'use client'

import { useState } from 'react'

interface DreamInputProps {
  onSubmit: (dream: string) => void
  isLoading: boolean
  error?: string
}

export default function DreamInput({ onSubmit, isLoading, error }: DreamInputProps) {
  const [dreamText, setDreamText] = useState('')

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault()
    onSubmit(dreamText)
  }

  return (
    <form onSubmit={handleSubmit} className="space-y-4">
      <div className="relative">
        <textarea
          value={dreamText}
          onChange={e => setDreamText(e.target.value)}
          placeholder="꿈 내용을 자세히 적어주세요...&#10;&#10;예) 커다란 황금 용이 나타나서 나를 등에 태우고 하늘 높이 날아올랐습니다. 구름 위에서 아래를 내려다보니 온 세상이 황금빛으로 빛나고 있었습니다..."
          rows={8}
          className="w-full bg-transparent border border-gold/30 rounded-sm px-5 py-4 text-hanji placeholder-earth/50 resize-none focus:outline-none focus:border-gold/60 focus:shadow-[0_0_15px_rgba(200,169,110,0.1)] transition-all duration-300 text-sm leading-relaxed font-sans"
          disabled={isLoading}
          maxLength={1000}
        />
        <div className="absolute bottom-3 right-4 text-earth/40 text-xs font-sans">
          {dreamText.length} / 1000
        </div>
      </div>

      {error && (
        <p className="text-crimson-light text-sm text-center py-2">{error}</p>
      )}

      <button
        type="submit"
        disabled={isLoading || !dreamText.trim()}
        className="w-full py-4 bg-gold text-ink font-bold font-serif-kr text-lg rounded-sm transition-all duration-300 hover:bg-gold-light hover:shadow-[0_0_25px_rgba(200,169,110,0.4)] disabled:opacity-40 disabled:cursor-not-allowed relative overflow-hidden group"
      >
        {isLoading ? (
          <span className="flex items-center justify-center gap-3">
            <span className="inline-block w-5 h-5 border-2 border-ink/30 border-t-ink rounded-full animate-spin" />
            <span>해몽 중...</span>
          </span>
        ) : (
          <span className="flex items-center justify-center gap-2">
            <span>해몽하기</span>
            <span className="text-ink/60">解夢</span>
          </span>
        )}
      </button>
    </form>
  )
}
