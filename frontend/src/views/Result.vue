<template>
  <div class="result-page">
    <div v-if="loading" class="loading-box">
      <a-spin size="large" tip="正在加载专属旅行计划..." />
    </div>

    <template v-else-if="plan">
      <div class="result-header">
        <div>
          <h1>{{ plan.city }} {{ plan.days.length }}日深度游</h1>
          <p class="date-range">📅 {{ plan.start_date }} 至 {{ plan.end_date }}</p>
        </div>
        <div class="header-actions">
          <a-button @click="exportMarkdown">📥 导出 Markdown 路书</a-button>
          <a-button type="primary" @click="router.push('/')">← 返回首页</a-button>
        </div>
      </div>

      <div class="summary-strip" v-if="plan.budget">
        <div class="stat-box">
          <span class="label">景点门票</span>
          <span class="val">¥{{ plan.budget.total_attractions }}</span>
        </div>
        <div class="stat-box">
          <span class="label">酒店住宿</span>
          <span class="val">¥{{ plan.budget.total_hotels }}</span>
        </div>
        <div class="stat-box">
          <span class="label">餐饮美食</span>
          <span class="val">¥{{ plan.budget.total_meals }}</span>
        </div>
        <div class="stat-box">
          <span class="label">市内交通</span>
          <span class="val">¥{{ plan.budget.total_transportation }}</span>
        </div>
        <div class="stat-box total">
          <span class="label">预估总预算</span>
          <span class="val">¥{{ plan.budget.total }}</span>
        </div>
      </div>

      <div v-if="plan.weather_info.length" class="weather-strip">
        <div v-for="w in plan.weather_info" :key="w.date" class="weather-chip">
          <span class="w-date">{{ w.date }}</span>
          <span class="w-desc">{{ w.day_weather }} / {{ w.night_weather }}</span>
          <span class="w-temp">{{ w.night_temp }}° ~ {{ w.day_temp }}°C</span>
        </div>
      </div>

      <div class="main-grid">
        <div class="left-itinerary">
          <div v-if="plan.overall_suggestions" class="tips-card">
            <strong>💡 行程贴士：</strong>{{ plan.overall_suggestions }}
          </div>

          <div v-for="day in plan.days" :key="day.day_index" class="day-card">
            <div class="day-head">
              <div>
                <span class="day-badge">DAY {{ day.day_index + 1 }}</span>
                <span class="day-date">{{ day.date }}</span>
              </div>
              <span class="day-trans">🚇 {{ day.transportation }}</span>
            </div>
            <p class="day-desc">{{ day.description }}</p>

            <div class="attraction-grid">
              <div v-for="attr in day.attractions" :key="attr.name" class="attr-card">
                <div class="attr-img-wrap">
                  <img
                    v-if="photoMap[attr.name]"
                    :src="photoMap[attr.name]"
                    :alt="attr.name"
                    class="attr-img"
                  />
                  <div v-else class="attr-placeholder">{{ attr.name }}</div>
                  <span class="price-pill">¥{{ attr.ticket_price }}</span>
                </div>
                <div class="attr-body">
                  <h4>{{ attr.name }}</h4>
                  <p class="attr-desc">{{ attr.description }}</p>
                  <div class="attr-meta">
                    <span>📍 {{ attr.address }}</span>
                    <span>⏱️ {{ attr.visit_duration }}分钟</span>
                  </div>
                </div>
              </div>
            </div>

            <div class="sub-info-row">
              <div v-if="day.hotel" class="sub-box">
                <div class="sub-title">🏨 推荐住宿</div>
                <div class="sub-name">{{ day.hotel.name }} <span class="cost">¥{{ day.hotel.estimated_cost }}/晚</span></div>
                <div class="sub-detail">{{ day.hotel.address }}</div>
              </div>

              <div v-if="day.meals.length" class="sub-box">
                <div class="sub-title">🍜 每日餐饮</div>
                <div v-for="m in day.meals" :key="m.type" class="meal-line">
                  <span class="meal-type">{{ mealLabel(m.type) }}</span>
                  <span>{{ m.name }}</span>
                  <span class="cost">¥{{ m.estimated_cost }}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <aside class="right-sticky">
          <MapPanel :plan="plan" />
          <ChatRefiner :plan="plan" @updated="handlePlanUpdated" />
        </aside>
      </div>
    </template>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { fetchTripDetail, fetchPoiPhoto } from '@/services/api'
import type { TripPlan } from '@/types'
import MapPanel from '@/components/MapPanel.vue'
import ChatRefiner from '@/components/ChatRefiner.vue'

const route = useRoute()
const router = useRouter()

const loading = ref(true)
const plan = ref<TripPlan | null>(null)
const photoMap = ref<Record<string, string>>({})

const mealLabel = (type: string) => {
  const map: Record<string, string> = { breakfast: '早餐', lunch: '午餐', dinner: '晚餐' }
  return map[type] || type
}

const loadPhotos = (trip: TripPlan) => {
  trip.days.forEach((day) => {
    day.attractions.forEach((attr) => {
      if (photoMap.value[attr.name]) return
      fetchPoiPhoto(attr.name, trip.city)
        .then((url) => {
          if (url) photoMap.value[attr.name] = url
        })
        .catch(() => {})
    })
  })
}

const handlePlanUpdated = (updated: TripPlan) => {
  plan.value = updated
  loadPhotos(updated)
}

const exportMarkdown = () => {
  if (!plan.value) return
  const lines: string[] = [
    `# ${plan.value.city} ${plan.value.days.length}日旅行路书`,
    `> 日期：${plan.value.start_date} ~ ${plan.value.end_date}`,
    '',
    `## 总体建议`,
    plan.value.overall_suggestions || '无',
    '',
  ]
  plan.value.days.forEach((day) => {
    lines.push(`## 第 ${day.day_index + 1} 天（${day.date}）`)
    lines.push(day.description, '')
    day.attractions.forEach((a, i) => {
      lines.push(`${i + 1}. **${a.name}**（门票 ¥${a.ticket_price}，游览 ${a.visit_duration} 分钟）— ${a.description}`)
    })
    if (day.hotel) lines.push(`\n- **住宿**：${day.hotel.name}（约 ¥${day.hotel.estimated_cost}/晚）`)
    lines.push('')
  })
  const blob = new Blob([lines.join('\n')], { type: 'text/markdown;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = `${plan.value.city}-${plan.value.days.length}日游路书.md`
  a.click()
  URL.revokeObjectURL(url)
}

onMounted(async () => {
  const id = Number(route.params.id)
  if (!id) {
    router.push('/')
    return
  }
  try {
    plan.value = await fetchTripDetail(id)
    loadPhotos(plan.value)
  } catch {
    message.error('加载旅行计划失败')
    router.push('/')
  } finally {
    loading.value = false
  }
})
</script>

<style scoped>
.loading-box {
  display: flex;
  justify-content: center;
  padding: 120px 0;
}
.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 20px;
}
.result-header h1 {
  margin: 0;
  font-size: 28px;
  font-weight: 800;
}
.date-range {
  margin: 4px 0 0;
  color: #64748b;
  font-size: 14px;
}
.header-actions {
  display: flex;
  gap: 10px;
}
.summary-strip {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 12px;
  margin-bottom: 16px;
}
.stat-box {
  background: rgba(255, 255, 255, 0.9);
  padding: 14px 16px;
  border-radius: 14px;
  display: flex;
  flex-direction: column;
  gap: 4px;
  border: 1px solid #e2e8f0;
}
.stat-box.total {
  background: linear-gradient(135deg, #2563eb, #7c3aed);
  color: #fff;
  border: none;
}
.stat-box .label {
  font-size: 12px;
  opacity: 0.78;
}
.stat-box .val {
  font-size: 20px;
  font-weight: 800;
}
.weather-strip {
  display: flex;
  gap: 10px;
  overflow-x: auto;
  margin-bottom: 20px;
  padding-bottom: 4px;
}
.weather-chip {
  background: #fff;
  border: 1px solid #e2e8f0;
  border-radius: 999px;
  padding: 6px 14px;
  font-size: 12px;
  display: flex;
  gap: 8px;
  white-space: nowrap;
}
.w-temp {
  color: #2563eb;
  font-weight: 700;
}
.main-grid {
  display: grid;
  grid-template-columns: 1.45fr 1fr;
  gap: 24px;
  align-items: start;
}
.tips-card {
  background: #eff6ff;
  border: 1px solid #bfdbfe;
  color: #1e40af;
  padding: 14px 16px;
  border-radius: 14px;
  margin-bottom: 18px;
  font-size: 13px;
  line-height: 1.6;
}
.day-card {
  background: rgba(255, 255, 255, 0.92);
  border-radius: 16px;
  padding: 20px;
  margin-bottom: 18px;
  box-shadow: 0 8px 24px rgba(15, 23, 42, 0.05);
  border: 1px solid #e2e8f0;
}
.day-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}
.day-badge {
  background: #2563eb;
  color: #fff;
  font-weight: 700;
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 999px;
  margin-right: 8px;
}
.day-date {
  font-weight: 600;
  color: #334155;
}
.day-trans {
  font-size: 12px;
  color: #64748b;
}
.day-desc {
  color: #475569;
  font-size: 14px;
  margin-bottom: 16px;
}
.attraction-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
  gap: 14px;
  margin-bottom: 16px;
}
.attr-card {
  border-radius: 12px;
  overflow: hidden;
  border: 1px solid #e2e8f0;
  background: #fff;
}
.attr-img-wrap {
  position: relative;
  height: 135px;
  background: linear-gradient(135deg, #dbeafe, #ede9fe);
}
.attr-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.attr-placeholder {
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 700;
  color: #4f46e5;
  padding: 12px;
  text-align: center;
}
.price-pill {
  position: absolute;
  top: 8px;
  right: 8px;
  background: rgba(15, 23, 42, 0.72);
  color: #fff;
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 999px;
}
.attr-body {
  padding: 12px;
}
.attr-body h4 {
  margin: 0 0 6px;
  font-size: 15px;
  font-weight: 700;
}
.attr-desc {
  font-size: 12px;
  color: #64748b;
  margin: 0 0 8px;
  line-height: 1.5;
}
.attr-meta {
  display: flex;
  justify-content: space-between;
  font-size: 11px;
  color: #94a3b8;
  gap: 6px;
}
.sub-info-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}
.sub-box {
  background: #f8fafc;
  padding: 12px;
  border-radius: 10px;
  font-size: 12px;
}
.sub-title {
  font-weight: 700;
  margin-bottom: 6px;
  color: #334155;
}
.sub-name {
  font-weight: 600;
  margin-bottom: 4px;
}
.sub-detail {
  color: #64748b;
}
.meal-line {
  display: flex;
  justify-content: space-between;
  gap: 6px;
  margin-bottom: 4px;
}
.meal-type {
  color: #2563eb;
  font-weight: 600;
}
.cost {
  color: #ea580c;
  font-weight: 600;
}
.right-sticky {
  position: sticky;
  top: 76px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}
@media (max-width: 1024px) {
  .main-grid,
  .sub-info-row {
    grid-template-columns: 1fr;
  }
  .summary-strip {
    grid-template-columns: repeat(2, 1fr);
  }
}
</style>