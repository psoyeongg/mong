import { Request, Response, NextFunction } from 'express'

export function errorHandler(err: Error, req: Request, res: Response, next: NextFunction) {
  console.error('Error:', err.message)

  if (err.message.includes('API key')) {
    return res.status(500).json({ message: 'AI 서비스 설정 오류입니다' })
  }

  if (err.message.includes('quota') || err.message.includes('rate')) {
    return res.status(429).json({ message: '잠시 후 다시 시도해주세요' })
  }

  res.status(500).json({
    message: err.message || '서버 오류가 발생했습니다',
  })
}
