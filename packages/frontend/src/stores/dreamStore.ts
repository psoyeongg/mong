import { atom } from 'recoil'

export interface DreamInterpretation {
  fortune: string        // 대길 | 길 | 평 | 흉 | 대흉
  fortuneSummary: string
  traditional: string
  psychological: string
  symbols: string[]
  advice: string
}

export interface JournalEntry {
  id: string
  dreamText: string
  result: DreamInterpretation
  createdAt: string
}

export const dreamInputState = atom<string>({
  key: 'dreamInputState',
  default: '',
})

export const dreamResultState = atom<DreamInterpretation | null>({
  key: 'dreamResultState',
  default: null,
})

export const dreamJournalState = atom<JournalEntry[]>({
  key: 'dreamJournalState',
  default: [],
  effects: [
    ({ setSelf, onSet }) => {
      // 로컬스토리지 퍼시스트
      if (typeof window !== 'undefined') {
        const saved = localStorage.getItem('dream-journal')
        if (saved) {
          try {
            setSelf(JSON.parse(saved))
          } catch {}
        }
      }
      onSet((newValue) => {
        if (typeof window !== 'undefined') {
          localStorage.setItem('dream-journal', JSON.stringify(newValue))
        }
      })
    },
  ],
})
