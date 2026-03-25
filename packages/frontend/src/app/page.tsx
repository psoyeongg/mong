'use client'

import Link from 'next/link'
import { useEffect, useState } from 'react'

const floatingSymbols = ['夢', '運', '吉', '福', '月', '雲', '星', '水']

export default function Home() {
  const [mounted, setMounted] = useState(false)

  useEffect(() => {
    setMounted(true)
  }, [])

  return (
    <div className="relative min-h-screen overflow-hidden">
      {/* 배경 먹 번짐 효과 */}
      <div className="absolute inset-0 pointer-events-none">
        <div className="absolute top-20 left-10 w-96 h-96 bg-crimson rounded-full ink-blur" />
        <div className="absolute bottom-20 right-10 w-80 h-80 bg-azure rounded-full ink-blur" />
        <div className="absolute top-1/2 left-1/2 -translate-x-1/2 -translate-y-1/2 w-[600px] h-[600px] bg-gold rounded-full opacity-5 blur-3xl" />
      </div>

      {/* 단청 패턴 */}
      <div className="absolute inset-0 pattern-danchung pointer-events-none" />

      {/* 떠다니는 한자들 */}
      {mounted && (
        <div className="absolute inset-0 pointer-events-none overflow-hidden">
          {floatingSymbols.map((symbol, i) => (
            <span
              key={i}
              className="absolute text-gold opacity-10 font-serif-kr select-none animate-float"
              style={{
                left: `${10 + (i * 11) % 80}%`,
                top: `${10 + (i * 13) % 70}%`,
                fontSize: `${2 + (i % 3)}rem`,
                animationDelay: `${i * 0.4}s`,
                animationDuration: `${3 + (i % 2)}s`,
              }}
            >
              {symbol}
            </span>
          ))}
        </div>
      )}

      {/* 메인 콘텐츠 */}
      <div className="relative z-10 flex flex-col items-center justify-center min-h-[calc(100vh-140px)] px-4 py-20">
        {/* 로고/타이틀 */}
        <div className="text-center mb-12 animate-fade-in">
          <div className="mb-4">
            <span className="inline-block text-6xl md:text-8xl font-serif-kr font-black text-gold text-glow-gold mb-2 select-none">
              몽
            </span>
            <span className="ml-3 text-3xl md:text-4xl text-earth-light font-serif-kr">
              夢
            </span>
          </div>

          <div className="flex items-center justify-center gap-3 mb-6">
            <div className="h-px w-16 bg-gradient-to-r from-transparent to-gold" />
            <span className="text-gold-light text-sm tracking-[0.3em] font-sans uppercase">
              AI Dream Interpreter
            </span>
            <div className="h-px w-16 bg-gradient-to-l from-transparent to-gold" />
          </div>

          <h1 className="text-xl md:text-2xl font-serif-kr text-hanji mb-4 leading-relaxed">
            당신의 꿈이 전하는 메시지
          </h1>
          <p className="text-earth-light text-base md:text-lg max-w-md mx-auto leading-loose">
            천 년의 전통 해몽과 현대 심리학이 만나<br/>
            당신만의 꿈 이야기를 해석합니다
          </p>
        </div>

        {/* CTA 버튼들 */}
        <div className="flex flex-col sm:flex-row gap-4 mb-16 animate-slide-up">
          <Link
            href="/interpret"
            className="group relative px-8 py-4 bg-gold text-ink font-bold text-lg rounded-sm transition-all duration-300 hover:bg-gold-light hover:shadow-[0_0_30px_rgba(200,169,110,0.5)] font-serif-kr text-center"
          >
            <span className="relative z-10">꿈 해몽하기</span>
            <div className="absolute inset-0 bg-gradient-to-r from-gold to-gold-light opacity-0 group-hover:opacity-100 transition-opacity rounded-sm" />
          </Link>
          <Link
            href="/journal"
            className="px-8 py-4 border border-gold/40 text-gold font-medium text-lg rounded-sm transition-all duration-300 hover:bg-gold/10 hover:border-gold/70 font-serif-kr text-center"
          >
            꿈 일기장
          </Link>
        </div>

        {/* 특징 카드들 */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 max-w-4xl w-full animate-fade-in">
          {[
            {
              icon: '📜',
              hanja: '傳',
              title: '전통 해몽',
              desc: '조선왕조실록부터 내려온 한국 전통 꿈 해석 체계',
            },
            {
              icon: '🧠',
              hanja: '心',
              title: '심리 분석',
              desc: '융 심리학 기반 무의식 탐구와 현대적 해석',
            },
            {
              icon: '✨',
              hanja: '運',
              title: '길흉 판단',
              desc: '대길·길·평·흉·대흉 5단계 운세 판단',
            },
          ].map((item, i) => (
            <div
              key={i}
              className="relative p-6 border border-gold/20 rounded-sm result-card-bg hover:border-gold/40 transition-all duration-300 group"
            >
              <div className="absolute top-3 right-4 text-3xl font-serif-kr text-gold/20 group-hover:text-gold/40 transition-colors">
                {item.hanja}
              </div>
              <div className="text-3xl mb-3">{item.icon}</div>
              <h3 className="text-gold font-serif-kr font-bold text-lg mb-2">{item.title}</h3>
              <p className="text-earth-light text-sm leading-relaxed">{item.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
