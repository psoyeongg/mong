const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:4000'

export async function interpretDream(dreamText: string) {
  const response = await fetch(`${API_BASE}/api/dream/interpret`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ dream: dreamText }),
  })

  if (!response.ok) {
    const error = await response.json()
    throw new Error(error.message || '해몽 서비스 오류가 발생했습니다')
  }

  return response.json()
}
