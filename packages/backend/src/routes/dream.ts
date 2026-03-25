import { Router } from 'express'
import { interpretDream } from '../controllers/dreamController'

const router = Router()

router.post('/interpret', interpretDream)

export default router
