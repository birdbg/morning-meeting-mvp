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
        <div v-if="meeting.ppt_url" style="margin-bottom: 10px; display: flex; gap: 8px; align-items: center;">
            <el-button type="primary" size="small" @click="openPpt">
              🎤 打开 PPT
            </el-button>
            <el-button size="small" @click="downloadPpt">
              📥 下载 PPT
            </el-button>
          </div>
        <!-- PPT画面区域 -->
        <div class="ppt-stage">
          <div v-if="meeting.ppt_url" class="ppt-viewer-placeholder">
            <div class="ppt-viewer-icon">📊</div>
            <div class="ppt-viewer-title">PPT 已准备就绪</div>
            <div class="ppt-viewer-desc">点击下方按钮在新窗口中打开 PowerPoint 演示</div>
            <div style="margin-top: 16px; display: flex; gap: 12px; justify-content: center;">
              <el-button type="primary" size="large" @click="openPpt">
                🎤 打开 PPT
              </el-button>
              <el-button size="large" @click="downloadPpt">
                📥 下载 PPT
              </el-button>
            </div>
            <div class="ppt-viewer-hint">
              <span v-if="currentIndex < meeting.slides.length">
                当前播放第 {{ currentIndex + 1 }} 页 / 共 {{ meeting.slides.length }} 页
              </span>
            </div>
          </div>
          <div v-else class="ppt-placeholder">
            <div class="ppt-placeholder-title">暂无 PPT</div>
            <div class="ppt-placeholder-desc">请先在详情页上传 PPT</div>
          </div>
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
               <el-progress :percentage="slideProgress" :format="(p: number) => p + '%'" />
             </div>
           </div>
    </div>
    
    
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

function openPpt() {
  if (meeting.value?.ppt_url) {
    window.open(baseUrl + meeting.value.ppt_url, '_blank')
  }
}

function openPptInNewWindow() {
  if (meeting.value?.ppt_url) {
    window.open(baseUrl + meeting.value.ppt_url, '_blank')
  }
}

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

const meetingPptUrl = computed(() => {
  const m = meeting.value || {}
  return (
    m.ppt_url ||
    m.ppt_file ||
    m.ppt_path ||
    m.pptx_url ||
    ''
  )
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
  // 检查当前页是否有音频
  const audioUrl = getSlideAudioUrl(currentIndex.value)
  
  if (audioUrl) {
    // 有音频，播放音频
    // 创建新的Audio对象来播放
    const audio = new Audio(baseUrl + audioUrl)
    audio.play().then(() => {
      isPlaying.value = true
      // 监听播放结束
      audio.onended = () => {
        onAudioEnded()
      }
      // 每秒更新进度
      audio.ontimeupdate = () => {
        currentTime.value = audio.currentTime
      }
      audio.onloadedmetadata = () => {
        currentDuration.value = audio.duration
      }
      // 保存audio对象以便暂停
      audioRef.value = audio as any
    }).catch(e => {
      console.log('自动播放被阻止，请手动点击播放', e)
    })
  } else if (!audioUrl) {
    // 没有音频，设置播报状态，2秒后自动翻页
    isPlaying.value = true
    if (autoNextEnabled.value) {
      startNoAudioTimer()
    }
  }
}

// 无音频时的自动翻页定时器
function startNoAudioTimer() {
  if (timer.value) clearTimeout(timer.value)
  timer.value = setTimeout(() => {
    if (currentIndex.value < meeting.value.slides.length - 1) {
      next()
      // 翻页后继续检查，如果新页面也没有音频，继续定时器
      setTimeout(() => {
        if (!getSlideAudioUrl(currentIndex.value) && isPlaying.value) {
          startNoAudioTimer()
        }
      }, 100)
    } else {
      pause()
    }
  }, 2000)
}

function pause() {
  if (audioRef.value && typeof audioRef.value.pause === 'function') {
    audioRef.value.pause()
  }
  if (timer.value) clearTimeout(timer.value)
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
    // 检查下一页是否有音频
    const nextAudioUrl = getSlideAudioUrl(currentIndex.value)
    if (nextAudioUrl) {
      // 有音频，500ms后自动播放
      setTimeout(() => start(), 500)
    } else {
      // 没有音频，设置播报状态并启动2秒定时器
      isPlaying.value = true
      startNoAudioTimer()
    }
  } else {
    pause()
  }
}

function onAudioError(e: Event) {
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
.ppt-stage {
  width: 100%;
  height: 520px;
  border: 1px solid #e5e7eb;
  border-radius: 12px;
  background: #f8fafc;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  box-sizing: border-box;
}

.ppt-page-image {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
  display: block;
}

.pdf-iframe {
  width: 100%;
  height: 100%;
  border: none;
  display: block;
}

.ppt-placeholder {
  text-align: center;
  color: #64748b;
  padding: 32px;
}

.ppt-placeholder-title {
  font-size: 20px;
  font-weight: 700;
  color: #334155;
  margin-bottom: 12px;
}

.ppt-placeholder-desc {
  font-size: 14px;
  line-height: 1.7;
}

.ppt-placeholder-page {
  margin-top: 16px;
  font-size: 14px;
  color: #94a3b8;
}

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

.ppt-viewer-placeholder {
  text-align: center;
  padding: 32px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
}

.ppt-viewer-icon {
  font-size: 64px;
  margin-bottom: 16px;
}

.ppt-viewer-title {
  font-size: 24px;
  font-weight: 700;
  color: #1a1a1a;
  margin-bottom: 8px;
}

.ppt-viewer-desc {
  font-size: 14px;
  color: #64748b;
  margin-bottom: 8px;
}

.ppt-viewer-hint {
  margin-top: 16px;
  font-size: 14px;
  color: #64748b;
}
</style>
