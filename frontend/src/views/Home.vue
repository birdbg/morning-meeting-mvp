
<template>
  <div>
    <h1>智能早会平台</h1>
    <button @click="generateMeeting">
      生成今日早会
    </button>
  </div>
</template>

<script setup>

const generateMeeting = async () => {

  await fetch("http://localhost:8000/api/meeting/generate", {
    method: "POST"
  })

  alert("生成成功")
}

</script>
