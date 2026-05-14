
<template>
  <div class="page">
    <div class="header">
      <div>
        <div class="title">系统设置</div>
        <div class="subtitle">配置大语言模型参数</div>
      </div>
      <el-button @click="$router.push('/')">返回首页</el-button>
    </div>
    <div class="card" style="max-width: 600px; width: 100%; box-sizing: border-box;">
      <el-form :model="config" label-width="120px" require-asterisk-position="right">
        <el-form-item label="API Key">
          <el-input 
            v-model="config.LLM_API_KEY" 
            type="password" 
            show-password
            placeholder="请输入API Key"
            style="width: 100%;"
          />
          <div style="font-size: 12px; color: #999; margin-top: 4px;">
            当前配置: {{ displayApiKey }}
          </div>
        </el-form-item>
        <el-form-item label="Base URL">
          <div style="display: flex; gap: 8px;">
            <el-input 
              v-model="config.LLM_BASE_URL" 
              placeholder="请输入API Base URL"
              style="flex: 1;"
            />
            <el-button 
              :loading="loadingModels" 
              @click="onQueryModels"
              :disabled="!config.LLM_BASE_URL"
            >
              查询模型
            </el-button>
          </div>
        </el-form-item>
        <el-form-item label="Model">
          <el-select 
            v-model="config.LLM_MODEL" 
            placeholder="请选择模型"
            style="width: 100%;"
            filterable
            allow-create
            default-first-option
          >
            <el-option
              v-for="model in modelList"
              :key="model"
              :label="model"
              :value="model"
            />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="loading" @click="onSave">保存配置</el-button>
          <el-button @click="onReset">重置</el-button>
          <el-button @click="onRestoreDefaults" type="warning">恢复默认</el-button>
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
import { getConfig, updateConfig, listModels } from '../api'
import { ElMessage } from 'element-plus'

const router = useRouter()
const loading = ref(false)
const loadingModels = ref(false)
const originalConfig = ref<any>({})
const modelList = ref<string[]>([])
const config = ref({
  LLM_API_KEY: '',
  LLM_BASE_URL: '',
  LLM_MODEL: ''
})

const DEFAULT_BASE_URL = 'https://api.openai.com/v1'
const DEFAULT_MODEL = 'gpt-4o-mini'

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

async function onQueryModels() {
  if (!config.value.LLM_BASE_URL) {
    ElMessage.warning('请先输入Base URL')
    return
  }
  loadingModels.value = true
  try {
    // 先保存当前的Base URL，然后调用API获取模型列表
    if (config.value.LLM_BASE_URL !== originalConfig.value.LLM_BASE_URL) {
      await updateConfig({ LLM_BASE_URL: config.value.LLM_BASE_URL })
    }
    const result = await listModels()
    if (result.models && result.models.length > 0) {
      modelList.value = result.models
      ElMessage.success(`获取到${result.models.length}个模型`)
    } else if (result.error) {
      ElMessage.error(result.error)
    } else {
      ElMessage.warning('未获取到模型列表')
    }
  } catch (e) {
    ElMessage.error('查询模型失败')
  } finally {
    loadingModels.value = false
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

function onRestoreDefaults() {
  config.value.LLM_BASE_URL = DEFAULT_BASE_URL
  config.value.LLM_MODEL = DEFAULT_MODEL
  modelList.value = [DEFAULT_MODEL]
  ElMessage.success(`已恢复默认配置：Base URL=${DEFAULT_BASE_URL}, Model=${DEFAULT_MODEL}`)
}

onMounted(load)
</script>
