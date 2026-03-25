'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'

const navItems = [
  { href: '/interpret', label: '해몽하기', hanja: '解' },
  { href: '/journal', label: '꿈 일기장', hanja: '記' },
]

export default function Header() {
  const pathname = usePathname()

  return (
    <header className="relative z-50 border-b border-gold/10">
      <div className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between">
        {/* 로고 */}
        <Link href="/" className="flex items-center gap-2 group">
          <span className="text-2xl font-serif-kr font-black text-gold text-glow-gold group-hover:text-gold-light transition-colors">
            몽
          </span>
          <span className="text-xs text-earth-light tracking-[0.2em] uppercase hidden sm:block">
            AI Dream
          </span>
        </Link>

        {/* 네비게이션 */}
        <nav className="flex items-center gap-1">
          {navItems.map(item => (
            <Link
              key={item.href}
              href={item.href}
              className={`flex items-center gap-1.5 px-4 py-2 rounded-sm text-sm font-serif-kr transition-all duration-200 ${
                pathname === item.href
                  ? 'text-gold bg-gold/10 border border-gold/30'
                  : 'text-earth-light hover:text-gold hover:bg-gold/5'
              }`}
            >
              <span className="text-xs opacity-60">{item.hanja}</span>
              <span>{item.label}</span>
            </Link>
          ))}
        </nav>
      </div>
    </header>
  )
}
