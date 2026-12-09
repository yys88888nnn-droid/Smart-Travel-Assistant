<template>
  <div class="app-shell">
    <header class="top-nav">
      <div class="brand" @click="$router.push('/')">
        <span class="logo">🧭</span>
        <span class="title">AI 智行 · 多智能体旅行规划师</span>
      </div>
      <div class="nav-tag">Multi-Agent · SSE · 高德实景</div>
    </header>
    <main class="main-container">
      <router-view />
    </main>
  </div>
</template>

<style>
* {
  box-sizing: border-box;
}
body {
  margin: 0;
  font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Microsoft YaHei', sans-serif;
  background: linear-gradient(135deg, #f0f5ff 0%, #f8fafc 50%, #eef2ff 100%);
  min-height: 100vh;
  color: #1e293b;
}
.top-nav {
  position: sticky;
  top: 0;
  z-index: 100;
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 14px 32px;
  background: rgba(255, 255, 255, 0.78);
  backdrop-filter: blur(12px);
  border-bottom: 1px solid rgba(148, 163, 184, 0.2);
}
.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
}
.logo {
  font-size: 24px;
}
.title {
  font-size: 18px;
  font-weight: 700;
  background: linear-gradient(90deg, #2563eb, #7c3aed);
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
}
.nav-tag {
  font-size: 12px;
  padding: 4px 12px;
  border-radius: 999px;
  background: #eff6ff;
  color: #2563eb;
  font-weight: 500;
}
.main-container {
  max-width: 1360px;
  margin: 0 auto;
  padding: 24px;
}
</style>