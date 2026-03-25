import express from 'express'
import cors from 'cors'
import helmet from 'helmet'
import morgan from 'morgan'
import dotenv from 'dotenv'
import dreamRoutes from './routes/dream'
import { errorHandler } from './middleware/errorHandler'

dotenv.config()

const app = express()
const PORT = process.env.PORT || 4000

app.use(helmet())
app.use(cors({
  origin: process.env.FRONTEND_URL || 'http://localhost:3000',
  credentials: true,
}))
app.use(morgan('dev'))
app.use(express.json({ limit: '10kb' }))

app.use('/api/dream', dreamRoutes)

app.get('/health', (req, res) => {
  res.json({ status: 'ok', service: 'dreamer-backend' })
})

app.use(errorHandler)

app.listen(PORT, () => {
  console.log(`🌙 몽(夢) 서버 실행 중: http://localhost:${PORT}`)
})

export default app
