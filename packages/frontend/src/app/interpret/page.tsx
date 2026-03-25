'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { useSetRecoilState } from 'recoil'
import { dreamResultState, dreamInputState } from '@/stores/dreamStore'
import DreamInput from '@/components/dream/DreamInput'

export default function InterpretPage() {
  const router = useRouter()
  const setDreamResult = useSetRecoilState(dreamResultState)
  const setDreamInput = useSetRecoilState(dreamInputState)
  const [isLoading, setIsLoading] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (dreamText: string) => {
    if (!dreamText.trim()) {
      setError('꿈 내용을 입력해주세요')
      return
    }

    setIsLoading(true)
    setError('')

    try {
      const response = await fetch('/api/dream/interpret', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ dream: dreamText }),
      })

      if (!response.ok) {
        throw new Error('해몽 중 오류가 발생했습니다')
      }

      const data = await response.json()
      setDreamInput(dreamText)
      setDreamResult(data.result)
      router.push('/result')
    } catch (err) {
      setError(err instanceof Error ? err.message : '오류가 발생했습니다')
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="relative min-h-screen">
      {/* 배경 효과 */}
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute top-0 left-1/4 w-64 h-64 bg-azure rounded-full ink-blur" />
        <div className="absolute bottom-0 right-1/4 w-64 h-64 bg-crimson rounded-full ink-blur" />
      </div>

      <div className="relative z-10 max-w-2xl mx-auto px-4 py-16">
        {/* 헤더 */}
        <div className="text-center mb-12">
          <div className="inline-block mb-4">
            <span className="text-5xl font-serif-kr font-black text-gold text-glow-gold">解夢</span>
          </div>
          <h1 className="text-2xl font-serif-kr text-hanji mb-3">꿈 해몽</h1>
          <div className="flex items-center justify-center gap-3">
            <div className="h-px w-12 bg-gradient-to-r from-transparent to-gold/40" />
            <p className="text-earth-light text-sm">꿈의 내용을 자세히 적어주세요</p>
            <div className="h-px w-12 bg-gradient-to-l from-transparent to-gold/40" />
          </div>
        </div>

        <DreamInput onSubmit={handleSubmit} isLoading={isLoading} error={error} />

        {/* 안내 텍스트 */}
        <div className="mt-8 p-4 border border-gold/10 rounded-sm">
          <p className="text-earth text-xs leading-relaxed text-center">
            💡 꿈에 등장한 인물, 장소, 사물, 색깔, 감정을 최대한 자세히 적으면<br/>더 정확한 해몽을 받을 수 있습니다
          </p>
        </div>
      </div>
    </div>
  )
}
