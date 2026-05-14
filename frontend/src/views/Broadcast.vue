
<template>
  <div class="page" v-if="meeting">
    <div class="header">
      <div>
        <div class="title">数字早会播报</div>
        <div class="subtitle">{{ meeting.title }} ｜ 第 {{ currentIndex + 1 }} / {{ meeting.slides.length }} 页</div>
      </div>
      <div>
        <el-button @click="$router.push(`/meeting/${meeting.id}`)">返回详情</el-button>
        <el-button type="primary" @click="start">开始播报</el-button>
        <el-button @click="pause">暂停</el-button>
        <el-button @click="prev">上一页</el-button>
        <el-button @click="next">下一页</el-button>
      </div>
    </div>
    <div style="display:grid;grid-template-columns:1fr 360px;gap:20px">
      <div class="slide-box" style="min-height:540px; display: flex; flex-direction: column;">
        <div v-if="meeting.ppt_url">
          <div style="margin-bottom: 10px;">
            <el-button type="primary" size="small" @click="showPptModal = true">
              打开PPT文档
            </el-button>
            <el-link :href="baseUrl + meeting.ppt_url" type="primary" target="_blank" style="margin-left: 10px;">
              下载PPT
            </el-link>
          </div>
        </div>
        <!-- PPT画面区域 -->
        <div class="ppt-preview">
          <div class="ppt-title">{{ currentSlide.title }}</div>
          <div class="ppt-content">{{ currentSlide.content }}</div>
        </div>
        <!-- 配套文字区域 -->
        <div class="slide-script" style="margin-top: auto; padding-top: 16px; border-top: 1px solid #eee;">
          <div style="font-weight: 600; color: #333; margin-bottom: 8px;">配套文字：</div>
          <div class="script">{{ currentSlide.script }}</div>
        </div>
      </div>
      <div class="card">
             <h3>AI播报字幕</h3>
             <div class="script">{{ currentSlide.script }}</div>
             <div v-if="currentSlide.recognized_text" style="margin-top:12px;padding:8px;background:#f5f5f5;border-radius:4px;font-size:13px">
               <strong>识别文本：</strong>{{ currentSlide.recognized_text }}
             </div>
             <div style="margin-top:24px">
               <audio
                 v-if="getSlideAudioUrl(currentIndex)"
                 ref="audioRef"
                 :src="baseUrl + getSlideAudioUrl(currentIndex)"
                 style="width:100%"
                 @timeupdate="onTimeUpdate"
                 @ended="onAudioEnded"
                 @loadedmetadata="onLoadedMetadata"
                 @error="onAudioError"
               ></audio>
               <el-alert v-else title="此页还没有生成语音，请先回到详情页生成。" type="warning" show-icon />
             </div>
             <div style="margin-top:16px;display:flex;align-items:center;gap:12px">
               <el-button type="primary" size="large" circle @click="togglePlay">
                 {{ isPlaying ? '⏸' : '▶' }}
               </el-button>
               <span style="min-width:80px">{{ formatTime(currentTime) }} / {{ formatTime(currentDuration) }}</span>
               <el-switch v-model="autoNextEnabled" active-text="播完自动翻页" />
             </div>
             <div style="margin-top:16px">
               <el-progress :percentage="slideProgress" :format="p => p + '%'" />
             </div>
           </div>
    </div>
    
    <!-- PPT预览弹窗 -->
    <el-dialog v-model="showPptModal" title="PPT文档预览" width="80%">
      <div style="text-align: center; padding: 20px;">
        <el-alert 
          title="提示" 
          type="info" 
          :closable="false"
          style="margin-bottom: 20px;"
        >
          <template #default>
            <p>Microsoft Office Online Viewer需要公网可访问的URL。</p>
            <p>请下载PPT后在本地查看，或配置公网访问地址。</p>
          </template>
        </el-alert>
        <el-button type="primary" @click="downloadPpt">下载PPT文档</el-button>
      </div>
    </el-dialog>
  </div>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, onUnmounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { getMeeting } from '../api'

const route = useRoute()
const meeting = ref<any>(null)
const currentIndex = ref(0)
const timer = ref<any>(null)
const audioRef = ref<HTMLAudioElement | null>(null)
const baseUrl = 'http://127.0.0.1:8000'
const showPptModal = ref(false)

// 新增播放控制相关状态
const isPlaying = ref(false)
const currentTime = ref(0)
const currentDuration = ref(0)
const autoNextEnabled = ref(true)

const currentSlide = computed(() => meeting.value?.slides?.[currentIndex.value] || {})
const slideProgress = computed(() => {
 if (!currentDuration.value) return 0
 return Math.round((currentTime.value / currentDuration.value) * 100)
})

function getSlideAudioUrl(idx: number) {
 if (!meeting.value?.slide_audio_urls) return null
 return meeting.value.slide_audio_urls[idx]
}

async function load() {
 meeting.value = await getMeeting(route.params.id as string)
}

function formatTime(seconds: number): string {
 const mins = Math.floor(seconds / 60)
 const secs = Math.floor(seconds % 60)
 return `${mins}:${secs.toString().padStart(2, '0')}`
}

function togglePlay() {
 if (isPlaying.value) {
   pause()
 } else {
   start()
 }
}

function start() {
 // 播放当前页音频
 if (audioRef.value) {
   audioRef.value.currentTime = 0
   audioRef.value.play().catch(e => {
     console.log('自动播放被阻止，请手动点击播放', e)
   })
   isPlaying.value = true
 }
}

function pause() {
 if (audioRef.value) {
   audioRef.value.pause()
 }
 if (timer.value) clearInterval(timer.value)
 isPlaying.value = false
}

function prev() {
 if (!meeting.value) return
 if (currentIndex.value > 0) {
   currentIndex.value--
 }
}

function next() {
 if (!meeting.value) return
 if (currentIndex.value < meeting.value.slides.length - 1) {
   currentIndex.value++
 } else {
   pause()
 }
}

function onTimeUpdate() {
 if (audioRef.value) {
   currentTime.value = audioRef.value.currentTime
 }
}

function onLoadedMetadata() {
 if (audioRef.value) {
   currentDuration.value = audioRef.value.duration
   // 如果有预设时长，使用预设值
   const slideDuration = currentSlide.value.duration
   if (slideDuration > 0) {
     currentDuration.value = slideDuration
   }
 }
}

function onAudioEnded() {
 // 当前页音频播放完毕
 isPlaying.value = false
 currentTime.value = 0
 
 if (autoNextEnabled.value && currentIndex.value < meeting.value.slides.length - 1) {
   next()
   // 自动播放下一页
   setTimeout(() => {
     if (getSlideAudioUrl(currentIndex.value)) {
       start()
     }
   }, 500)
 } else {
   pause()
 }
}

function onAudioError(e: Event) {
 console.log('音频加载失败', e)
 isPlaying.value = false
 // 如果音频失败，仍可以手动翻页
}

function downloadPpt() {
 if (meeting.value?.ppt_url) {
   window.open(baseUrl + meeting.value.ppt_url, '_blank')
 }
}

// 监听当前页变化，重置播放状态并加载新页面音频
watch(currentIndex, () => {
 isPlaying.value = false
 currentTime.value = 0
 currentDuration.value = 0
 
 if (audioRef.value) {
   audioRef.value.pause()
   audioRef.value.currentTime = 0
 }
})

onMounted(load)
onUnmounted(() => {
 if (timer.value) clearInterval(timer.value)
})
</script>

<style scoped>
.ppt-preview {
  background: linear-gradient(135deg, #fff, #eef4ff);
  border-radius: 12px;
  padding: 24px;
  min-height: 300px;
  border: 1px solid #dce6f8;
  flex: 1;
}
.ppt-title {
  font-size: 28px;
  font-weight: 800;
  margin-bottom: 16px;
  color: #1a1a1a;
}
.ppt-content {
  font-size: 18px;
  line-height: 1.8;
  white-space: pre-line;
  color: #333;
}
</style>
