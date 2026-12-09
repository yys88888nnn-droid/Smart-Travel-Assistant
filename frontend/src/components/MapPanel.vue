<template>
  <div class="map-wrapper">
    <div class="map-toolbar">
      <span class="map-title">🗺️ 行程路线地图</span>
      <div class="day-filters">
        <a-tag
          :color="selectedDay === -1 ? 'blue' : 'default'"
          class="day-chip"
          @click="selectedDay = -1"
        >
          全部
        </a-tag>
        <a-tag
          v-for="(day, idx) in plan.days"
          :key="idx"
          :color="selectedDay === idx ? dayColors[idx % dayColors.length] : 'default'"
          class="day-chip"
          @click="selectedDay = idx"
        >
          第{{ idx + 1 }}天
        </a-tag>
      </div>
    </div>
    <div ref="mapContainer" class="amap-box"></div>
  </div>
</template>

<script setup lang="ts">
import { ref, watch, onMounted, onUnmounted } from 'vue'
import AMapLoader from '@amap/amap-jsapi-loader'
import type { TripPlan } from '@/types'

const props = defineProps<{ plan: TripPlan }>()

const mapContainer = ref<HTMLElement | null>(null)
const selectedDay = ref<number>(-1)
const dayColors = ['#2563eb', '#7c3aed', '#059669', '#ea580c', '#db2777', '#0891b2']

let AMapLib: any = null
let mapInstance: any = null

const renderOverlays = () => {
  if (!AMapLib || !mapInstance) return
  mapInstance.clearMap()

  const overlays: any[] = []

  props.plan.days.forEach((day, dayIdx) => {
    if (selectedDay.value !== -1 && selectedDay.value !== dayIdx) return

    const color = dayColors[dayIdx % dayColors.length]
    const path: [number, number][] = []

    day.attractions.forEach((attr, attrIdx) => {
      const lng = attr.location?.longitude
      const lat = attr.location?.latitude
      if (!lng || !lat) return

      path.push([lng, lat])

      const marker = new AMapLib.Marker({
        position: [lng, lat],
        title: attr.name,
        content: `<div style="background:${color};color:#fff;padding:4px 8px;border-radius:999px;font-size:12px;font-weight:700;box-shadow:0 2px 8px rgba(0,0,0,0.25);white-space:nowrap;">D${dayIdx + 1}-${attrIdx + 1} ${attr.name}</div>`,
        offset: new AMapLib.Pixel(-20, -14),
      })

      const infoWindow = new AMapLib.InfoWindow({
        content: `<div style="padding:6px 4px;max-width:220px;">
          <div style="font-weight:700;font-size:14px;margin-bottom:4px;">${attr.name}</div>
          <div style="font-size:12px;color:#64748b;">📍 ${attr.address}</div>
          <div style="font-size:12px;color:#2563eb;margin-top:4px;">🎫 门票约 ¥${attr.ticket_price} · 建议 ${attr.visit_duration} 分钟</div>
        </div>`,
        offset: new AMapLib.Pixel(0, -18),
      })

      marker.on('click', () => infoWindow.open(mapInstance, marker.getPosition()))
      mapInstance.add(marker)
      overlays.push(marker)
    })

    if (path.length >= 2) {
      const polyline = new AMapLib.Polyline({
        path,
        strokeColor: color,
        strokeWeight: 4,
        strokeOpacity: 0.85,
        showDir: true,
      })
      mapInstance.add(polyline)
      overlays.push(polyline)
    }
  })

  if (overlays.length > 0) {
    mapInstance.setFitView(overlays, false, [50, 50, 50, 50])
  }
}

const initMap = async () => {
  if (!mapContainer.value) return
  try {
    if (import.meta.env.VITE_AMAP_SECURITY_CODE) {
      ;(window as any)._AMapSecurityConfig = {
        securityJsCode: import.meta.env.VITE_AMAP_SECURITY_CODE,
      }
    }

    AMapLib = await AMapLoader.load({
      key: import.meta.env.VITE_AMAP_WEB_JS_KEY,
      version: '2.0',
      plugins: ['AMap.Marker', 'AMap.Polyline', 'AMap.InfoWindow'],
    })

    mapInstance = new AMapLib.Map(mapContainer.value, {
      zoom: 12,
      viewMode: '2D',
    })

    renderOverlays()
  } catch (err) {
    console.error('高德地图初始化失败:', err)
  }
}

watch([() => props.plan, selectedDay], () => {
  renderOverlays()
}, { deep: true })

onMounted(() => {
  initMap()
})

onUnmounted(() => {
  if (mapInstance) {
    mapInstance.destroy()
    mapInstance = null
  }
})
</script>

<style scoped>
.map-wrapper {
  background: rgba(255, 255, 255, 0.9);
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 8px 24px rgba(37, 99, 235, 0.08);
  border: 1px solid rgba(226, 232, 240, 0.9);
}
.map-toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  padding: 12px 16px;
  border-bottom: 1px solid #e2e8f0;
}
.map-title {
  font-weight: 700;
  font-size: 15px;
}
.day-filters {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.day-chip {
  cursor: pointer;
  margin: 0;
  border-radius: 999px;
}
.amap-box {
  width: 100%;
  height: 360px;
}
</style>