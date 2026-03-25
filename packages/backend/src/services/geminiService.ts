import { GoogleGenerativeAI } from '@google/generative-ai'

const genAI = new GoogleGenerativeAI(process.env.GEMINI_API_KEY || '')

const SYSTEM_PROMPT = `당신은 한국 전통 꿈해몽 전문가이자 융 심리학 분석가입니다.
사용자의 꿈을 분석하여 다음 형식의 JSON으로 응답하세요.

응답 규칙:
1. 반드시 유효한 JSON만 반환하세요 (설명 텍스트 없이)
2. fortune 필드는 반드시 "대길", "길", "평", "흉", "대흉" 중 하나여야 합니다
3. 한국 전통 해몽의 관점(길흉, 재물운, 관계운 등)과 현대 심리학(융의 원형론, 무의식)을 결합하세요
4. 문체는 권위 있고 심오하되 현대적으로 작성하세요 (힙한 전통 K-Hip 감성)

응답 JSON 형식:
{
  "fortune": "길",
  "fortuneSummary": "한 줄 요약 (20자 이내)",
  "traditional": "전통 해몽 해석 (100~150자)",
  "psychological": "융 심리학 기반 분석 (100~150자)",
  "symbols": ["꿈 속 핵심 상징 1", "핵심 상징 2", "핵심 상징 3"],
  "advice": "오늘의 실천 조언 (50~80자)"
}`

export async function generateDreamInterpretation(dreamText: string) {
  const model = genAI.getGenerativeModel({
    model: 'gemini-1.5-flash',
    generationConfig: {
      responseMimeType: 'application/json',
      temperature: 0.7,
      maxOutputTokens: 1024,
    },
    systemInstruction: SYSTEM_PROMPT,
  })

  const prompt = `다음 꿈을 해몽해주세요:\n\n"${dreamText}"`

  const result = await model.generateContent(prompt)
  const response = result.response
  const text = response.text()

  try {
    const parsed = JSON.parse(text)

    // 필수 필드 검증
    const requiredFields = ['fortune', 'fortuneSummary', 'traditional', 'psychological', 'symbols', 'advice']
    for (const field of requiredFields) {
      if (!parsed[field]) {
        throw new Error(`Missing field: ${field}`)
      }
    }

    const validFortunes = ['대길', '길', '평', '흉', '대흉']
    if (!validFortunes.includes(parsed.fortune)) {
      parsed.fortune = '평'
    }

    return parsed
  } catch {
    throw new Error('해몽 결과 파싱에 실패했습니다. 다시 시도해주세요.')
  }
}
