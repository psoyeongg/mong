import type { Metadata } from 'next'
import './globals.css'
import RecoilProvider from '@/components/RecoilProvider'
import Header from '@/components/layout/Header'
import Footer from '@/components/layout/Footer'

export const metadata: Metadata = {
  title: '몽 (夢) | AI 꿈해몽',
  description: '전통과 현대가 만나는 AI 꿈해몽 서비스. 당신의 꿈이 전하는 메시지를 해석해드립니다.',
  keywords: '꿈해몽, AI 해몽, 꿈풀이, 길몽, 흉몽, 태몽',
  openGraph: {
    title: '몽 (夢) | AI 꿈해몽',
    description: '전통과 현대가 만나는 AI 꿈해몽',
    type: 'website',
  },
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="ko">
      <body className="bg-ink text-hanji min-h-screen font-sans">
        <RecoilProvider>
          <div className="flex flex-col min-h-screen">
            <Header />
            <main className="flex-1">
              {children}
            </main>
            <Footer />
          </div>
        </RecoilProvider>
      </body>
    </html>
  )
}
