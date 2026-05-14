
<template>
  <div class="page">
    <div class="header">
      <div>
        <div class="title">系统设置</div>
        <div class="subtitle">配置大语言模型参数</div>
      </div>
      <el-button @click="$router.push('/')">返回首页</el-button>
    </div>
    <div class="card" style="max-width: 600px;">
      <el-form :model="config" label-width="120px">
        <el-form-item label="API Key">
          <el-input 
            v-model="config.LLM_API_KEY" 
            type="password" 
            show-password
            placeholder="请输入API Key"
          />
          <div style="font-size: 12px; color: #999; margin-top: 4px;">
            当前配置: {{ displayApiKey }}
          </div>
        </el-form-item>
        <el-form-item label="Base URL">
          <el-input 
            v-model="config.LLM_BASE_URL" 
            placeholder="请输入API Base URL"
          />
        </el-form-item>
        <el-form-item label="Model">
          <el-input 
            v-model="config.LLM_MODEL" 
            placeholder="请输入模型名称"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="onSave">保存配置</el-button>
          <el-button @click="onReset">重置</el-button>
        </el-form-item>
      </el-form>
      <el-alert 
        title="提示" 
        type="info" 
        :closable="false"
        style="margin-top: 20px;"
      >
        <template #default>
          <p>配置会保存到后端的.env文件中。</p>
          <p>如果不配置API Key，系统将使用本地规则生成早会内容。</p>
        </template>
      </el-alert>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { getConfig, updateConfig } from '../api'
import { ElMessage } from 'element-plus'

const router = useRouter()
const loading = ref(false)
const originalConfig = ref<any>({})
const config = ref({
  LLM_API_KEY: '',
  LLM_BASE_URL: '',
  LLM_MODEL: ''
})

const displayApiKey = computed(() => {
  if (!originalConfig.value.LLM_API_KEY) {
    return '未配置'
  }
  return originalConfig.value.LLM_API_KEY
})

async function load() {
  try {
    const data = await getConfig()
    originalConfig.value = { ...data }
    // 只显示非密码字段
    config.value.LLM_BASE_URL = data.LLM_BASE_URL
    config.value.LLM_MODEL = data.LLM_MODEL
  } catch (e) {
    ElMessage.error('加载配置失败')
  }
}

async function onSave() {
  loading.value = true
  try {
    // 只发送有变化的字段
    const updateData: any = {}
    if (config.value.LLM_API_KEY) {
      updateData.LLM_API_KEY = config.value.LLM_API_KEY
    }
    if (config.value.LLM_BASE_URL !== originalConfig.value.LLM_BASE_URL) {
      updateData.LLM_BASE_URL = config.value.LLM_BASE_URL
    }
    if (config.value.LLM_MODEL !== originalConfig.value.LLM_MODEL) {
      updateData.LLM_MODEL = config.value.LLM_MODEL
    }
    
    await updateConfig(updateData)
    ElMessage.success('配置保存成功！')
    await load() // 重新加载
    config.value.LLM_API_KEY = '' // 清空输入框
  } catch (e) {
    ElMessage.error('保存配置失败')
  } finally {
    loading.value = false
  }
}

function onReset() {
  load()
  config.value.LLM_API_KEY = ''
}

onMounted(load)
</script>
