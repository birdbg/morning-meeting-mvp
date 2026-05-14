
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
      <div class="slide-box" style="min-height:540px">
        <div v-if="meeting.ppt_url">
          <div style="margin-bottom: 10px;">
            <el-button type="primary" size="small" @click="showPptModal = true">
              打开PPT文档
            </el-button>
            <el-link :href="baseUrl + meeting.ppt_url" type="primary" target="_blank" style="margin-left: 10px;">
              下载PPT
            </el-link>
          </div>
          <div class="slide-title">{{ currentSlide.title }}</div>
          <div class="slide-content">{{ currentSlide.content }}</div>
        </div>
        <div v-else>
          <div class="slide-title">{{ currentSlide.title }}</div>
          <div class="slide-content">{{ currentSlide.content }}</div>
        </div>
      </div>
      <div class="card">
        <h3>AI播报字幕</h3>
        <div class="script">{{ currentSlide.script }}</div>
        <div style="margin-top:24px">
          <audio 
            v-if="getSlideAudioUrl(currentIndex)" 
            ref="audioRef" 
            :src="baseUrl + getSlideAudioUrl(currentIndex)" 
            controls 
            style="width:100%"
            @ended="onAudioEnded"
            @error="onAudioError"
          ></audio>
          <el-alert v-else title="此页还没有生成语音，请先回到详情页生成。" type="warning" show-icon />
        </div>
        <div style="margin-top:24px">
          <el-progress :percentage="progress" />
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

const currentSlide = computed(() => meeting.value?.slides?.[currentIndex.value] || {})
const progress = computed(() => !meeting.value ? 0 : Math.round(((currentIndex.value + 1) / meeting.value.slides.length) * 100))

function getSlideAudioUrl(idx: number) {
  if (!meeting.value?.slide_audio_urls) return null
  return meeting.value.slide_audio_urls[idx]
}

async function load() {
  meeting.value = await getMeeting(route.params.id as string)
}

function start() {
  // 播放当前页音频
  if (audioRef.value) {
    audioRef.value.currentTime = 0
    audioRef.value.play().catch(e => {
      console.log('自动播放被阻止，请手动点击播放', e)
    })
  }
}

function pause() {
  if (audioRef.value) {
    audioRef.value.pause()
  }
  if (timer.value) clearInterval(timer.value)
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

function onAudioEnded() {
  // 当前页音频播放完毕，自动跳到下一页
  if (currentIndex.value < meeting.value.slides.length - 1) {
    next()
  } else {
    pause()
  }
}

function onAudioError(e: Event) {
  console.log('音频加载失败', e)
  // 如果音频失败，仍可以手动翻页
}

function downloadPpt() {
  if (meeting.value?.ppt_url) {
    window.open(baseUrl + meeting.value.ppt_url, '_blank')
  }
}

// 监听当前页变化，自动播放新页面音频
watch(currentIndex, () => {
  if (audioRef.value && getSlideAudioUrl(currentIndex.value)) {
    audioRef.value.currentTime = 0
    audioRef.value.play().catch(e => {
      console.log('自动播放被阻止', e)
    })
  }
})

onMounted(load)
onUnmounted(() => {
  if (timer.value) clearInterval(timer.value)
})
</script>
