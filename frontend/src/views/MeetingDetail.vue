<template>
  <div class="page" v-if="meeting">
    <div class="header">
      <div>
        <div class="title">{{ meeting.title }}</div>
        <div class="subtitle">日期：{{ meeting.date }} ｜ 生成时间：{{ meeting.created_at }}</div>
      </div>
      <div>
        <el-button @click="$router.push('/')">返回首页</el-button>
        <el-upload
          :show-file-list="false"
          :before-upload="beforeUpload"
          :on-success="onUploadSuccess"
          :on-error="onUploadError"
          action="#"
          accept=".pptx,.ppt"
        >
          <el-button type="warning" :loading="uploadLoading">上传PPT</el-button>
        </el-upload>
        <el-button type="success" :loading="audioLoading" @click="onGenerateAllAudio">生成全部语音</el-button>
        <el-button type="primary" @click="$router.push(`/broadcast/${meeting.id}`)">进入播报</el-button>
      </div>
    </div>
    <div class="card">
      <h3>早会摘要</h3>
      <p class="script">{{ meeting.summary }}</p>
      <p v-if="meeting.ppt_url">
        <el-link :href="baseUrl + meeting.ppt_url" type="primary" target="_blank">下载PPT</el-link>
      </p>
    </div>
    <div style="display:grid;grid-template-columns:260px 1fr 360px;gap:16px;margin-top:20px">
      <div class="card">
        <h3>页面目录</h3>
        <el-menu :default-active="String(currentIndex)" @select="idx => currentIndex = Number(idx)">
          <el-menu-item v-for="(s, idx) in meeting.slides" :index="String(idx)" :key="s.page_no">
            {{ s.page_no }}. {{ s.title }}
            <el-tag v-if="hasSlideAudio(idx)" type="success" size="small" style="margin-left:8px">音频</el-tag>
          </el-menu-item>
        </el-menu>
      </div>
      <div class="slide-box">
        <div class="slide-header">
          <div class="slide-title">{{ currentSlide.title }}</div>
          <div style="display:flex;gap:8px">
            <el-button size="small" @click="toggleEdit">
              {{ isEditing ? '完成编辑' : '编辑' }}
            </el-button>
          </div>
        </div>
        <div v-if="isEditing">
          <el-form label-width="80px" label-position="top">
            <el-form-item label="标题">
              <el-input v-model="editingSlide.title" />
            </el-form-item>
            <el-form-item label="内容">
              <el-input v-model="editingSlide.content" type="textarea" :rows="6" />
            </el-form-item>
            <el-form-item label="播报稿">
              <el-input v-model="editingSlide.script" type="textarea" :rows="4" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="saveSlide">保存</el-button>
              <el-button @click="cancelEdit">取消</el-button>
            </el-form-item>
          </el-form>
        </div>
        <div v-else>
          <div class="slide-content">{{ currentSlide.content }}</div>
          <div style="margin-top:16px;display:flex;gap:8px;flex-wrap:wrap">
            <el-button size="small" type="warning" :loading="regenerateLoading" @click="onRegenerateScript">
              重新生成播报稿
            </el-button>
            <el-button size="small" type="success" :loading="singleAudioLoading" @click="onGenerateSingleAudio">
              生成此页语音
            </el-button>
          </div>
          <audio 
            v-if="getSlideAudioUrl(currentIndex)" 
            :src="baseUrl + getSlideAudioUrl(currentIndex)" 
            controls 
            style="width:100%;margin-top:8px"
          />
        </div>
      </div>
      <div class="card">
        <h3>逐页播报稿</h3>
        <div class="script">{{ currentSlide.script }}</div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { useRoute } from 'vue-router'
import { getMeeting, uploadPPT, updateSlide, regenerateScript, generateSlideAudio, generateAllSlideAudio } from '../api'
import { ElMessage } from 'element-plus'

const route = useRoute()
const meeting = ref<any>(null)
const currentIndex = ref(0)
const uploadLoading = ref(false)
const audioLoading = ref(false)
const singleAudioLoading = ref(false)
const regenerateLoading = ref(false)
const isEditing = ref(false)
const editingSlide = ref({ title: '', content: '', script: '' })
const baseUrl = 'http://127.0.0.1:8000'

const currentSlide = computed(() => meeting.value?.slides?.[currentIndex.value] || {})

async function load() {
  meeting.value = await getMeeting(route.params.id as string)
}

function hasSlideAudio(idx: number) {
  if (!meeting.value?.slide_audio_urls) return false
  return !!meeting.value.slide_audio_urls[idx]
}

function getSlideAudioUrl(idx: number) {
  if (!meeting.value?.slide_audio_urls) return null
  return meeting.value.slide_audio_urls[idx]
}

function toggleEdit() {
  if (isEditing.value) {
    cancelEdit()
  } else {
    editingSlide.value = {
      title: currentSlide.value.title || '',
      content: currentSlide.value.content || '',
      script: currentSlide.value.script || ''
    }
    isEditing.value = true
  }
}

function cancelEdit() {
  isEditing.value = false
}

async function saveSlide() {
  try {
    meeting.value = await updateSlide(
      route.params.id as string,
      currentIndex.value,
      editingSlide.value
    )
    ElMessage.success('保存成功！')
    isEditing.value = false
  } catch (e) {
    ElMessage.error('保存失败')
  }
}

async function onRegenerateScript() {
  regenerateLoading.value = true
  try {
    meeting.value = await regenerateScript(route.params.id as string, currentIndex.value)
    ElMessage.success('播报稿已重新生成！')
  } catch (e) {
    ElMessage.error('重新生成失败')
  } finally {
    regenerateLoading.value = false
  }
}

async function onGenerateAllAudio() {
  audioLoading.value = true
  try {
    meeting.value = await generateAllSlideAudio(route.params.id as string)
    ElMessage.success('全部语音生成成功！')
  } catch (e) {
    ElMessage.error('语音生成失败')
  } finally {
    audioLoading.value = false
  }
}

async function onGenerateSingleAudio() {
  singleAudioLoading.value = true
  try {
    meeting.value = await generateSlideAudio(route.params.id as string, currentIndex.value)
    ElMessage.success('语音生成成功！')
  } catch (e) {
    ElMessage.error('语音生成失败')
  } finally {
    singleAudioLoading.value = false
  }
}

async function beforeUpload(file: File) {
  const isPPT = file.name.endsWith('.pptx') || file.name.endsWith('.ppt')
  if (!isPPT) {
    ElMessage.error('只能上传PPT文件!')
    return false
  }
  const isLt10M = file.size / 1024 / 1024 < 10
  if (!isLt10M) {
    ElMessage.error('PPT文件大小不能超过10MB!')
    return false
  }
  
  uploadLoading.value = true
  try {
    meeting.value = await uploadPPT(route.params.id as string, file)
    ElMessage.success('PPT上传成功，内容已更新!')
  } catch (error) {
    ElMessage.error('PPT上传失败')
  } finally {
    uploadLoading.value = false
  }
  return false
}

function onUploadSuccess() {
}

function onUploadError() {
  ElMessage.error('PPT上传失败')
  uploadLoading.value = false
}

onMounted(load)
</script>

<style scoped>
.slide-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}
.slide-header .slide-title {
  margin-bottom: 0;
}
</style>
