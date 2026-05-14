
<template>
  <div class="page">
    <div class="header">
      <div>
        <div class="title">制造管控中心智能早会播报平台</div>
        <div class="subtitle">V1 演示版：Mock数据 → AI摘要 → PPT → 语音 → 自动播报</div>
      </div>
      <div style="display: flex; gap: 10px;">
        <el-button size="large" @click="$router.push('/settings')">系统设置</el-button>
        <el-button type="primary" size="large" :loading="loading" @click="onGenerate">生成今日早会</el-button>
      </div>
    </div>
    <div class="grid grid-3">
      <div class="card">
        <div>生产完成率</div>
        <div class="metric">98.2%</div>
      </div>
      <div class="card">
        <div>设备异常</div>
        <div class="metric">3项</div>
      </div>
      <div class="card">
        <div>质量合格率</div>
        <div class="metric">99.12%</div>
      </div>
    </div>
    <div class="card" style="margin-top:20px">
      <h3>演示说明</h3>
      <p>点击右上角按钮后，系统会调用后端生成早会内容，并自动生成 PPT。进入详情页后可以查看逐页内容，再生成语音并进入播报页面。</p>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref } from 'vue';
import { useRouter } from 'vue-router';
import { generateMeeting } from '../api';

const router = useRouter();
const loading = ref(false);

async function onGenerate() {
  loading.value = true;
  try {
    const meeting = await generateMeeting();
    router.push(`/meeting/${meeting.id}`)
  } finally {
    loading.value = false
  }
}
</script>
