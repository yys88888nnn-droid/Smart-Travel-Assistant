<template>
  <div class="refiner-card">
    <div class="refiner-header">
      <span>💬 AI 对话式行程微调</span>
      <a-tag color="purple">Refiner Agent</a-tag>
    </div>

    <div class="quick-prompts">
      <button
        v-for="tip in quickTips"
        :key="tip"
        class="quick-chip"
        :disabled="submitting"
        @click="sendInstruction(tip)"
      >
        {{ tip }}
      </button>
    </div>

    <div class="chat-history">
      <div v-if="messages.length === 0" class="chat-empty">
        告诉我你想怎么调整，比如“第2天太赶了，少去一个景点”或“把住宿换成性价比更高的”，我会帮你局部更新行程并自动刷新地图！
      </div>
      <div v-for="(msg, idx) in messages" :key="idx" :class="['chat-msg', msg.role]">
        <div class="bubble">{{ msg.text }}</div>
      </div>
    </div>

    <div class="chat-input-bar">
      <a-input
        v-model:value="inputText"
        placeholder="输入你的修改要求，回车发送..."
        :disabled="submitting"
        @pressEnter="handleSend"
      />
      <a-button type="primary" :loading="submitting" @click="handleSend">微调</a-button>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue'
import { message } from 'ant-design-vue'
import { refineTrip } from '@/services/api'
import type { TripPlan } from '@/types'

const props = defineProps<{ plan: TripPlan }>()
const emit = defineEmits<{ (e: 'updated', plan: TripPlan): void }>()

const inputText = ref('')
const submitting = ref(false)
const messages = ref<{ role: 'user' | 'ai'; text: string }[]>([])

const quickTips = [
  '第1天行程太紧了，改轻松一点',
  '把总预算控制在更实惠的范围',
  '晚餐换成更地道的本地特色菜',
]

const sendInstruction = async (text: string) => {
  const instruction = text.trim()
  if (!instruction || submitting.value) return

  messages.value.push({ role: 'user', text: instruction })
  inputText.value = ''
  submitting.value = true

  try {
    const updated = await refineTrip(props.plan.id, props.plan, instruction)
    messages.value.push({ role: 'ai', text: '✅ 已按你的要求更新行程、预算和地图，并已自动保存！' })
    emit('updated', updated)
    message.success('行程微调完成！')
  } catch (err: any) {
    messages.value.push({ role: 'ai', text: `❌ 微调失败：${err.message || '请稍后重试'}` })
    message.error('行程微调失败')
  } finally {
    submitting.value = false
  }
}

const handleSend = () => {
  sendInstruction(inputText.value)
}
</script>

<style scoped>
.refiner-card {
  background: rgba(255, 255, 255, 0.92);
  border-radius: 16px;
  padding: 16px;
  box-shadow: 0 8px 24px rgba(37, 99, 235, 0.08);
  border: 1px solid rgba(226, 232, 240, 0.9);
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.refiner-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-weight: 700;
  font-size: 15px;
}
.quick-prompts {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.quick-chip {
  border: 1px solid #dbeafe;
  background: #eff6ff;
  color: #1d4ed8;
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 999px;
  cursor: pointer;
  transition: all 0.2s;
}
.quick-chip:hover:not(:disabled) {
  background: #2563eb;
  color: #fff;
}
.chat-history {
  min-height: 150px;
  max-height: 240px;
  overflow-y: auto;
  background: #f8fafc;
  border-radius: 12px;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.chat-empty {
  font-size: 12px;
  color: #64748b;
  line-height: 1.6;
}
.chat-msg {
  display: flex;
}
.chat-msg.user {
  justify-content: flex-end;
}
.chat-msg.ai {
  justify-content: flex-start;
}
.bubble {
  max-width: 85%;
  padding: 8px 12px;
  border-radius: 12px;
  font-size: 13px;
  line-height: 1.5;
}
.chat-msg.user .bubble {
  background: linear-gradient(90deg, #2563eb, #4f46e5);
  color: #fff;
}
.chat-msg.ai .bubble {
  background: #fff;
  color: #1e293b;
  border: 1px solid #e2e8f0;
}
.chat-input-bar {
  display: flex;
  gap: 8px;
}
</style>