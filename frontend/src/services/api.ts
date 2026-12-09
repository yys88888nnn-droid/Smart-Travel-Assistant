import axios from 'axios'
import type { TripRequest, TripPlan, TripRecordSummary, SSEProgressEvent } from '@/types'

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'

const http = axios.create({
  baseURL: API_BASE_URL,
  timeout: 120000,
})

export async function planTripStream(
  payload: TripRequest,
  onEvent: (ev: SSEProgressEvent) => void
): Promise<TripPlan> {
  const response = await fetch(`${API_BASE_URL}/api/trip/plan/stream`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  })

  if (!response.ok || !response.body) {
    throw new Error(`请求失败: HTTP ${response.status}`)
  }

  const reader = response.body.getReader()
  const decoder = new TextDecoder('utf-8')
  let buffer = ''
  let finalPlan: TripPlan | null = null

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop() || ''

    for (const rawLine of lines) {
      const line = rawLine.trim()
      if (!line.startsWith('data:')) continue
      const jsonStr = line.slice(5).trim()
      if (!jsonStr) continue

      const event: SSEProgressEvent = JSON.parse(jsonStr)
      onEvent(event)

      if (event.type === 'error') {
        throw new Error(event.message || '规划失败')
      }
      if (event.type === 'result' && event.data) {
        finalPlan = event.data
      }
    }
  }

  if (!finalPlan) {
    throw new Error('未收到完整的旅行计划结果')
  }
  return finalPlan
}

export async function refineTrip(
  tripId: number | undefined,
  currentPlan: TripPlan,
  instruction: string
): Promise<TripPlan> {
  const res = await http.post('/api/trip/refine', {
    trip_id: tripId,
    current_plan: currentPlan,
    instruction,
  })
  return res.data.data
}

export async function fetchTripHistory(): Promise<TripRecordSummary[]> {
  const res = await http.get('/api/trip/history')
  return res.data.data
}

export async function fetchTripDetail(tripId: number): Promise<TripPlan> {
  const res = await http.get(`/api/trip/${tripId}`)
  return res.data.data
}

export async function deleteTripRecord(tripId: number): Promise<void> {
  await http.delete(`/api/trip/${tripId}`)
}

export async function fetchPoiPhoto(name: string, city: string): Promise<string | null> {
  const res = await http.get('/api/poi/photo', { params: { name, city } })
  return res.data.data?.photo_url || null
}