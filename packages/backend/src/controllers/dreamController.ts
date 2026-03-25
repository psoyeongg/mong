import { Request, Response, NextFunction } from 'express'
import { generateDreamInterpretation } from '../services/geminiService'

export async function interpretDream(req: Request, res: Response, next: NextFunction) {
  try {
    const { dream } = req.body

    if (!dream || typeof dream !== 'string') {
      return res.status(400).json({ message: '꿈 내용을 입력해주세요' })
    }

    if (dream.trim().length < 10) {
      return res.status(400).json({ message: '꿈 내용을 10자 이상 입력해주세요' })
    }

    if (dream.length > 1000) {
      return res.status(400).json({ message: '꿈 내용은 1000자 이내로 입력해주세요' })
    }

    const result = await generateDreamInterpretation(dream)
    res.json({ result })
  } catch (error) {
    next(error)
  }
}
