'use client'

import { useRecoilState } from 'recoil'
import { dreamJournalState } from '@/stores/dreamStore'
import DreamCard from '@/components/dream/DreamCard'
import Link from 'next/link'

export default function JournalPage() {
  const [journal, setJournal] = useRecoilState(dreamJournalState)

  const handleDelete = (id: string) => {
    setJournal(prev => prev.filter(entry => entry.id !== id))
  }

  return (
    <div className="relative min-h-screen">
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute top-10 left-20 w-64 h-64 bg-azure rounded-full ink-blur" />
      </div>

      <div className="relative z-10 max-w-4xl mx-auto px-4 py-12">
        {/* 헤더 */}
        <div className="flex items-center justify-between mb-10">
          <div>
            <h1 className="text-3xl font-serif-kr font-black text-gold text-glow-gold">夢 日記</h1>
            <p className="text-earth-light text-sm mt-1 font-serif-kr">꿈 일기장</p>
          </div>
          <Link
            href="/interpret"
            className="px-5 py-2.5 bg-gold text-ink font-bold rounded-sm hover:bg-gold-light transition-all duration-300 font-serif-kr text-sm"
          >
            + 새 꿈 기록
          </Link>
        </div>

        {/* 통계 */}
        {journal.length > 0 && (
          <div className="grid grid-cols-3 gap-4 mb-8">
            {[
              { label: '기록된 꿈', value: journal.length, unit: '개' },
              {
                label: '길몽',
                value: journal.filter(e => ['대길', '길'].includes(e.result?.fortune || '')).length,
                unit: '개',
              },
              {
                label: '흉몽',
                value: journal.filter(e => ['흉', '대흉'].includes(e.result?.fortune || '')).length,
                unit: '개',
              },
            ].map((stat, i) => (
              <div key={i} className="p-4 border border-gold/20 rounded-sm text-center">
                <p className="text-2xl font-bold text-gold font-serif-kr">{stat.value}</p>
                <p className="text-earth-light text-xs mt-1">{stat.label}</p>
              </div>
            ))}
          </div>
        )}

        {/* 꿈 목록 */}
        {journal.length === 0 ? (
          <div className="text-center py-20">
            <p className="text-5xl mb-6 font-serif-kr text-gold/20">夢</p>
            <p className="text-earth-light text-lg font-serif-kr mb-2">아직 기록된 꿈이 없습니다</p>
            <p className="text-earth text-sm mb-8">꿈을 해몽하고 일기장에 저장해보세요</p>
            <Link
              href="/interpret"
              className="px-6 py-3 bg-gold text-ink font-bold rounded-sm hover:bg-gold-light transition-all font-serif-kr"
            >
              첫 번째 꿈 해몽하기
            </Link>
          </div>
        ) : (
          <div className="grid gap-4">
            {journal.map(entry => (
              <DreamCard key={entry.id} entry={entry} onDelete={handleDelete} />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
