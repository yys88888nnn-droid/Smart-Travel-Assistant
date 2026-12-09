<template>
  <div class="home-page">
    <section class="hero">
      <h1>下一站，想去哪里？</h1>
      <p>多智能体并发检索真实景点、天气与酒店，几秒钟为你定制专属路线</p>
    </section>

    <div class="content-grid">
      <div class="glass-card form-card">
        <div class="card-header">
          <h2>✈️ 定制你的旅行计划</h2>
        </div>

        <a-form layout="vertical" @finish="handleSubmit">
          <div class="form-row-3">
            <a-form-item label="目的地城市" required>
              <a-input v-model:value="form.city" placeholder="例如：杭州、成都、北京" size="large" />
            </a-form-item>

            <a-form-item label="出发日期" required>
              <a-input v-model:value="form.start_date" type="date" size="large" />
            </a-form-item>

            <a-form-item label="旅行天数 (1-15天)" required>
              <a-input-number v-model:value="form.travel_days" :min="1" :max="15" size="large" style="width: 100%" />
            </a-form-item>
          </div>

          <div class="form-row-2">
            <a-form-item label="交通方式偏好">
              <a-select v-model:value="form.transportation" size="large">
                <a-select-option value="公共交通">🚇 公共交通</a-select-option>
                <a-select-option value="自驾">🚗 自驾游</a-select-option>
                <a-select-option value="打车/网约车">🚕 打车/网约车</a-select-option>
                <a-select-option value="步行+骑行">🚲 步行+骑行</a-select-option>
              </a-select>
            </a-form-item>

            <a-form-item label="住宿偏好">
              <a-select v-model:value="form.accommodation" size="large">
                <a-select-option value="经济型酒店">🏠 经济型酒店</a-select-option>
                <a-select-option value="舒适型酒店">🏨 舒适型酒店</a-select-option>
                <a-select-option value="豪华酒店">🌟 豪华五星酒店</a-select-option>
                <a-select-option value="特色民宿">🏡 特色民宿</a-select-option>
              </a-select>
            </a-form-item>
          </div>

          <a-form-item label="旅行风格（可多选）">
            <div class="tag-group">
              <a-checkable-tag
                v-for="tag in preferenceOptions"
                :key="tag"
                :checked="form.preferences.includes(tag)"
                @change="(checked: boolean) => togglePreference(tag, checked)"
                class="style-tag"
              >
                {{ tag }}
              </a-checkable-tag>
            </div>
          </a-form-item>

          <a-form-item label="补充要求（可选）">
            <a-textarea
              v-model:value="form.free_text_input"
              :rows="2"
              placeholder="例如：带老人小孩行程别太赶、想吃地道本帮菜、总预算控制在3000以内..."
            />
          </a-form-item>

          <a-button
            type="primary"
            @click="handleSubmit"
            size="large"
            block
            :loading="loading"
            class="submit-btn"
          >
            {{ loading ? '多智能体正在并发协作中...' : '✨ 开始生成专属行程' }}
          </a-button>
        </a-form>

        <div v-if="loading || progressLogs.length > 0" class="progress-panel">
          <div class="progress-top">
            <span class="progress-title">🤖 实时规划进度</span>
            <span class="progress-percent">{{ progressPercent }}%</span>
          </div>
          <a-progress
            :percent="progressPercent"
            :show-info="false"
            :stroke-color="{ from: '#2563eb', to: '#7c3aed' }"
            status="active"
          />
          <ul class="progress-logs">
            <li v-for="(log, idx) in progressLogs" :key="idx">{{ log }}</li>
          </ul>
        </div>
      </div>

      <aside class="glass-card history-card">
        <div class="card-header">
          <h2>🗂️ 历史行程档案</h2>
          <a-tag color="blue">{{ historyList.length }} 条</a-tag>
        </div>

        <div v-if="historyList.length === 0" class="empty-history">
          <p>还没有保存过行程</p>
          <span>生成后会自动存入本地 SQLite 数据库</span>
        </div>

        <div v-else class="history-list">
          <div
            v-for="item in historyList"
            :key="item.id"
            class="history-item"
            @click="openHistory(item.id)"
          >
            <div class="history-info">
              <div class="history-title">{{ item.title }}</div>
              <div class="history-meta">{{ item.start_date }} ~ {{ item.end_date }}</div>
              <div class="history-time">创建于 {{ item.created_at }}</div>
            </div>
            <a-popconfirm
              title="确定删除这条历史行程吗？"
              ok-text="删除"
              cancel-text="取消"
              @confirm.stop="handleDelete(item.id)"
            >
              <a-button type="text" danger size="small" @click.stop>删除</a-button>
            </a-popconfirm>
          </div>
        </div>
      </aside>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { message } from 'ant-design-vue'
import { planTripStream, fetchTripHistory, deleteTripRecord } from '@/services/api'
import type { TripRecordSummary, TripRequest } from '@/types'

const router = useRouter()

const today = new Date()
const defaultStart = new Date(today.getTime() + 86400000).toISOString().slice(0, 10)

const form = reactive({
  city: '杭州',
  start_date: defaultStart,
  travel_days: 3,
  transportation: '公共交通',
  accommodation: '舒适型酒店',
  preferences: ['自然风光', '美食探店'] as string[],
  free_text_input: '',
})

const preferenceOptions = [
  '历史文化',
  '自然风光',
  '美食探店',
  '网红打卡',
  '亲子休闲',
  '艺术博物馆',
  '夜游夜景',
  '购物逛街',
]

const loading = ref(false)
const progressPercent = ref(0)
const progressLogs = ref<string[]>([])
const historyList = ref<TripRecordSummary[]>([])

const togglePreference = (tag: string, checked: boolean) => {
  if (checked && !form.preferences.includes(tag)) {
    form.preferences.push(tag)
  } else if (!checked) {
    form.preferences = form.preferences.filter((t) => t !== tag)
  }
}

const calcEndDate = (start: string, days: number): string => {
  const d = new Date(start)
  d.setDate(d.getDate() + Math.max(days - 1, 0))
  return d.toISOString().slice(0, 10)
}

const loadHistory = async () => {
  try {
    historyList.value = await fetchTripHistory()
  } catch (err) {
    console.error('加载历史记录失败:', err)
  }
}

const handleSubmit = async () => {
  if (!form.city.trim()) {
    message.warning('请输入目的地城市')
    return
  }

  loading.value = true
  progressPercent.value = 5
  progressLogs.value = ['📡 正在连接后端多智能体引擎...']

  const payload: TripRequest = {
    city: form.city.trim(),
    start_date: form.start_date,
    end_date: calcEndDate(form.start_date, form.travel_days),
    travel_days: form.travel_days,
    transportation: form.transportation,
    accommodation: form.accommodation,
    preferences: form.preferences,
    free_text_input: form.free_text_input,
  }

  try {
    const plan = await planTripStream(payload, (ev) => {
      if (ev.type === 'progress') {
        if (typeof ev.percent === 'number') progressPercent.value = ev.percent
        if (ev.message) progressLogs.value.push(ev.message)
      }
    })
    message.success('行程生成成功！')
    if (plan.id) {
      router.push(`/result/${plan.id}`)
    }
  } catch (err: any) {
    message.error(err.message || '生成行程失败，请检查后端服务')
  } finally {
    loading.value = false
  }
}

const openHistory = (id: number) => {
  router.push(`/result/${id}`)
}

const handleDelete = async (id: number) => {
  try {
    await deleteTripRecord(id)
    message.success('已删除')
    await loadHistory()
  } catch {
    message.error('删除失败')
  }
}

onMounted(() => {
  loadHistory()
})
</script>

<style scoped>
.hero {
  text-align: center;
  padding: 20px 0 32px;
}
.hero h1 {
  font-size: 36px;
  font-weight: 800;
  margin-bottom: 10px;
  background: linear-gradient(90deg, #1d4ed8, #7c3aed);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
.hero p {
  font-size: 15px;
  color: #64748b;
  margin: 0;
}
.content-grid {
  display: grid;
  grid-template-columns: 1.65fr 1fr;
  gap: 24px;
  align-items: start;
}
.glass-card {
  background: rgba(255, 255, 255, 0.88);
  backdrop-filter: blur(12px);
  border-radius: 18px;
  padding: 24px;
  box-shadow: 0 10px 30px rgba(37, 99, 235, 0.08);
  border: 1px solid rgba(255, 255, 255, 0.9);
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 18px;
}
.card-header h2 {
  font-size: 18px;
  font-weight: 700;
  margin: 0;
}
.form-row-3 {
  display: grid;
  grid-template-columns: 1.2fr 1.2fr 1fr;
  gap: 14px;
}
.form-row-2 {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
}
.tag-group {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}
.style-tag {
  padding: 4px 12px;
  border-radius: 999px;
  border: 1px solid #cbd5e1;
  font-size: 13px;
}
.submit-btn {
  height: 46px;
  font-size: 16px;
  font-weight: 600;
  border-radius: 12px;
  background: linear-gradient(90deg, #2563eb, #7c3aed);
  border: none;
}
.progress-panel {
  margin-top: 20px;
  padding: 16px;
  background: #f8fafc;
  border-radius: 12px;
  border: 1px solid #e2e8f0;
}
.progress-top {
  display: flex;
  justify-content: space-between;
  font-size: 13px;
  font-weight: 600;
  margin-bottom: 6px;
}
.progress-percent {
  color: #2563eb;
}
.progress-logs {
  list-style: none;
  padding: 10px 0 0;
  margin: 0;
  font-size: 13px;
  color: #475569;
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.empty-history {
  text-align: center;
  padding: 48px 16px;
  color: #94a3b8;
}
.empty-history p {
  font-size: 15px;
  margin-bottom: 6px;
  color: #64748b;
}
.history-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-height: 520px;
  overflow-y: auto;
}
.history-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px;
  border-radius: 12px;
  background: #f8fafc;
  border: 1px solid #e2e8f0;
  cursor: pointer;
  transition: all 0.2s;
}
.history-item:hover {
  background: #eff6ff;
  border-color: #93c5fd;
  transform: translateY(-2px);
}
.history-title {
  font-weight: 700;
  font-size: 15px;
  color: #1e293b;
}
.history-meta {
  font-size: 12px;
  color: #2563eb;
  margin-top: 4px;
}
.history-time {
  font-size: 11px;
  color: #94a3b8;
  margin-top: 2px;
}
@media (max-width: 900px) {
  .content-grid,
  .form-row-3,
  .form-row-2 {
    grid-template-columns: 1fr;
  }
}
</style>