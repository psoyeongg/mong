'use client'

import { useSetRecoilState } from 'recoil'
import { dreamJournalState, dreamInputState } from '@/stores/dreamStore'
import { useRecoilValue } from 'recoil'
import type { DreamInterpretation } from '@/stores/dreamStore'

const fortuneConfig = {
  대길: { color: 'text-gold', bg: 'bg-gold/10 border-gold/30', symbol: '◎', label: '大吉' },
  길: { color: 'text-gold-light', bg: 'bg-gold/5 border-gold/20', symbol: '○', label: '吉' },
  평: { color: 'text-earth-light', bg: 'bg-earth/5 border-earth/20', symbol: '△', label: '平' },
  흉: { color: 'text-crimson-light', bg: 'bg-crimson/5 border-crimson/20', symbol: '▽', label: '凶' },
  대흉: { color: 'text-crimson', bg: 'bg-crimson/10 border-crimson/30', symbol: '●', label: '大凶' },
}

interface DreamResultProps {
  result: DreamInterpretation
}

export default function DreamResult({ result }: DreamResultProps) {
  const dreamInput = useRecoilValue(dreamInputState)
  const setJournal = useSetRecoilState(dreamJournalState)
  const fortune = fortuneConfig[result.fortune as keyof typeof fortuneConfig] || fortuneConfig['평']

  const handleSave = () => {
    const entry = {
      id: Date.now().toString(),
      dreamText: dreamInput,
      result,
      createdAt: new Date().toISOString(),
    }
    setJournal(prev => [entry, ...prev])
    alert('꿈 일기장에 저장되었습니다')
  }

  return (
    <div className="space-y-5 animate-slide-up">
      {/* 길흉 판단 */}
      <div className={`p-5 border rounded-sm ${fortune.bg} text-center`}>
        <div className={`text-5xl font-serif-kr font-black mb-2 ${fortune.color}`}>
          {fortune.label}
        </div>
        <div className={`text-lg font-serif-kr ${fortune.color}`}>{result.fortune}</div>
        <p className="text-hanji-dark text-sm mt-2">{result.fortuneSummary}</p>
      </div>

      {/* 전통 해몽 */}
      <div className="p-5 border border-gold/20 rounded-sm">
        <h3 className="text-gold font-serif-kr font-bold mb-3 flex items-center gap-2">
          <span className="text-lg">📜</span> 전통 해몽
        </h3>
        <p className="text-hanji text-sm leading-relaxed">{result.traditional}</p>
      </div>

      {/* 심리학적 분석 */}
      <div className="p-5 border border-azure/30 rounded-sm">
        <h3 className="text-azure-light font-serif-kr font-bold mb-3 flex items-center gap-2">
          <span className="text-lg">🧠</span> 심리학적 분석
        </h3>
        <p className="text-hanji text-sm leading-relaxed">{result.psychological}</p>
      </div>

      {/* 핵심 상징 */}
      {result.symbols && result.symbols.length > 0 && (
        <div className="p-5 border border-gold/20 rounded-sm">
          <h3 className="text-gold font-serif-kr font-bold mb-3 flex items-center gap-2">
            <span className="text-lg">✨</span> 핵심 상징
          </h3>
          <div className="flex flex-wrap gap-2">
            {result.symbols.map((symbol, i) => (
              <span
                key={i}
                className="px-3 py-1.5 border border-gold/30 text-gold-light text-sm rounded-sm font-serif-kr"
              >
                {symbol}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* 실천 조언 */}
      <div className="p-5 border border-earth/30 rounded-sm">
        <h3 className="text-earth-light font-serif-kr font-bold mb-3 flex items-center gap-2">
          <span className="text-lg">💡</span> 오늘의 조언
        </h3>
        <p className="text-hanji text-sm leading-relaxed">{result.advice}</p>
      </div>

      {/* 저장 버튼 */}
      <button
        onClick={handleSave}
        className="w-full py-3 border border-gold/40 text-gold font-serif-kr rounded-sm hover:bg-gold/10 transition-all duration-300 text-sm"
      >
        꿈 일기장에 저장하기
      </button>
    </div>
  )
}
