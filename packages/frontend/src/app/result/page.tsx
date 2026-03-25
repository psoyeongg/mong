'use client'

import { useEffect } from 'react'
import { useRouter } from 'next/navigation'
import { useRecoilValue } from 'recoil'
import { dreamResultState, dreamInputState } from '@/stores/dreamStore'
import DreamResult from '@/components/dream/DreamResult'
import Link from 'next/link'

export default function ResultPage() {
  const router = useRouter()
  const dreamResult = useRecoilValue(dreamResultState)
  const dreamInput = useRecoilValue(dreamInputState)

  useEffect(() => {
    if (!dreamResult) {
      router.replace('/interpret')
    }
  }, [dreamResult, router])

  if (!dreamResult) return null

  return (
    <div className="relative min-h-screen">
      {/* 배경 효과 */}
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute top-20 right-10 w-72 h-72 bg-gold rounded-full opacity-5 blur-3xl" />
        <div className="absolute bottom-20 left-10 w-72 h-72 bg-crimson rounded-full opacity-5 blur-3xl" />
      </div>

      <div className="relative z-10 max-w-3xl mx-auto px-4 py-12">
        {/* 헤더 */}
        <div className="text-center mb-10">
          <span className="text-4xl font-serif-kr font-black text-gold text-glow-gold">解夢 結果</span>
          <div className="flex items-center justify-center gap-3 mt-3">
            <div className="h-px w-12 bg-gradient-to-r from-transparent to-gold/40" />
            <p className="text-earth-light text-sm font-serif-kr">해몽 결과</p>
            <div className="h-px w-12 bg-gradient-to-l from-transparent to-gold/40" />
          </div>
        </div>

        {/* 입력한 꿈 내용 */}
        <div className="mb-6 p-4 border border-gold/20 rounded-sm bg-gold/5">
          <p className="text-earth text-xs mb-2 font-serif-kr">당신의 꿈</p>
          <p className="text-hanji-dark text-sm leading-relaxed line-clamp-3">{dreamInput}</p>
        </div>

        {/* 결과 컴포넌트 */}
        <DreamResult result={dreamResult} />

        {/* 액션 버튼 */}
        <div className="flex flex-col sm:flex-row gap-4 mt-10 justify-center">
          <Link
            href="/interpret"
            className="px-6 py-3 bg-gold text-ink font-bold rounded-sm hover:bg-gold-light transition-all duration-300 font-serif-kr text-center hover:shadow-[0_0_20px_rgba(200,169,110,0.4)]"
          >
            다른 꿈 해몽하기
          </Link>
          <Link
            href="/journal"
            className="px-6 py-3 border border-gold/40 text-gold rounded-sm hover:bg-gold/10 transition-all duration-300 font-serif-kr text-center"
          >
            꿈 일기장에 저장
          </Link>
        </div>
      </div>
    </div>
  )
}
