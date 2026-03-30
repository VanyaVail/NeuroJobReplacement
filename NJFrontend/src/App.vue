<script setup>
import { ref, onMounted } from 'vue'

const highest_chance = ref([])
const lowest_chance = ref([])
const search_job = ref("")
const result = ref(null)
const isLoading = ref(false)

const askJob = async () => {
  isLoading.value = true
  try {
    const response = await fetch("http://localhost:8000/jobs_ask/", {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({ job: search_job.value })
    });
    if (!response.ok) {
      throw new Error(`HTTP error! Status: ${response.status}`);
    }
    const data = await response.json();
    result.value = data;
    search_job.value = ""
  } catch (error) {
    console.error("Error fetching jobs:", error);
  } finally {
    isLoading.value = false;
  }
};

const fetchTops = async () => {
  try {
    const response = await fetch("http://localhost:8000/jobs_ask/top");
    const data = await response.json();
    highest_chance.value = data.highest
    lowest_chance.value = data.lowest
  } catch (error) {
    console.error("Error fetching jobs:", error);
  }
}

// Функция для определения цвета ползунка
const getBarColor = (score, invert = false) => {
  const num = Number(score) || 0;
  if (invert) {
    if (num <= 40) return '#ff5252'; 
    if (num <= 70) return '#fb8c00'; 
    return '#4caf50'; 
  } else {
    if (num <= 40) return '#4caf50';
    if (num <= 70) return '#fb8c00';
    return '#ff5252';
  }
}

onMounted(() => {
  fetchTops()
})
</script>

<template>
  <div class="welcome"><h1>Спроси нейросеть о замене профессии</h1></div>
  
  <div class="tops">
    <div class="highest">
      <h4>Наибольший шанс замены профессии </h4>
      <ul>
        <li v-for="(item, index) in highest_chance" :key="index">
          <span v-for="(chance, job_title) in item" :key="job_title">
            {{ job_title }} - {{ chance }}/100
          </span>
        </li>
      </ul>
    </div>
    <div class="lowest">
      <h4>Наименьший шанс замены профессии </h4>
      <ul>
        <li v-for="(item, index) in lowest_chance" :key="index">
          <span v-for="(chance, job_title) in item" :key="job_title">
            {{ job_title }} - {{ chance }}/100
          </span>
        </li>
      </ul>
    </div>
  </div>

  <div class="response_block">
    <div class="response">
      
      <div v-if="!isLoading && result && result.is_valid_job" class="metrics-container">
        
        <div class="metric">
          <span>Вовлеченность человека: {{ result.human_engagement_score }}</span>
          <div class="progress-bg">
            <div class="progress-fill" :style="{ width: result.human_engagement_score + '%', backgroundColor: getBarColor(result.human_engagement_score, true) }"></div>
          </div>
        </div>

        <div class="metric">
          <span>Потенциал автоматизации: {{ result.automation_potential_score }}</span>
          <div class="progress-bg">
            <div class="progress-fill" :style="{ width: result.automation_potential_score + '%', backgroundColor: getBarColor(result.automation_potential_score) }"></div>
          </div>
        </div>

        <div class="metric">
          <span>Развитие ИИ в этой сфере: {{ result.ai_skills_score }}</span>
          <div class="progress-bg">
            <div class="progress-fill" :style="{ width: result.ai_skills_score + '%', backgroundColor: getBarColor(result.ai_skills_score) }"></div>
          </div>
        </div>

      </div>

      <div class="answer">
        <div v-if="isLoading">Анализ профессии...</div>
        <div v-else-if="result">
          <h5>{{ result.explanation }}</h5>
        </div>
        <div v-else>Ожидание профессии...</div>
      </div>
      
      <div class="bottom_sec">
        <input v-model="search_job" @keyup.enter="askJob" placeholder="Введите профессию...">
        <button @click="askJob" :disabled="isLoading"> -></button>
      </div>
    </div>
  </div>
</template>

<style>
body {
  background-color: #121212;
  color: #e0e0e0;
  margin: 0;
  font-family: sans-serif;
}
</style>

<style scoped>
h1, h5 {
  margin: 0.5rem 0;
}

.metrics-container {
  width: 90%;
  max-width: 600px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 5px;
}

.metric span {
  font-size: 0.85rem;
  color: #cfcfcf;
  margin-bottom: 5px;
  display: inline-block;
  font-weight: bold;
}

.progress-bg {
  width: 100%;
  height: 8px;
  background-color: #2c2c2c;
  border-radius: 4px;
  overflow: hidden;
  border: 1px solid #444;
}

.progress-fill {
  height: 100%;
  border-radius: 4px;
  transition: width 0.8s ease-out, background-color 0.8s ease-out; 
}

.welcome {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 1rem;
  text-align: center;
  color: #bb86fc; 
}

.tops {
  display: flex;
  justify-content: center;
  flex-wrap: wrap; 
  gap: 20px;
  padding: 1rem;
}

.tops ul, .answer ul {
  list-style-type: none;
  padding: 0;
  margin: 0;
}

.lowest, .highest {
  background-color: #1e1e1e; 
  border: 1px solid #333;
  border-radius: 12px;
  padding: 1.5rem;
  flex: 1 1 300px; 
  max-width: 400px;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.3);
  text-align: center;
}

.lowest h4, .highest h4 {
  margin-top: 0px;
}

.lowest ul li, .highest ul li {
  margin-top: 10px;
  color: #cfcfcf;
  font-size: 0.95rem;
}

.response_block {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin: 0 auto;
  margin-top: 20px;
  width: 95%;
  max-width: 900px;
  padding-bottom: 120px; 
}

.answer {
  background-color: #1e1e1e;
  border: 1px solid #333;
  width: 90%; 
  max-width: 600px;
  min-height: 15vh;
  max-height: 40vh;
  border-radius: 12px;
  padding: 1.5rem;
  box-sizing: border-box;
  overflow-y: auto;
  color: #e0e0e0;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.3);
  scrollbar-width: thin;
  scrollbar-color: #bb86fc #1e1e1e;
}

.answer::-webkit-scrollbar {
  width: 8px;
}

.answer::-webkit-scrollbar-track {
  background: #1e1e1e;
}

.answer::-webkit-scrollbar-thumb {
  background-color: #bb86fc;
  border-radius: 10px;
}

.response {
  display: flex;
  flex-direction: column; 
  align-items: center; 
  gap: 15px; 
  position: fixed;
  bottom: 0;
  left: 0;
  width: 100%;
  background: linear-gradient(to top, #121212 90%, transparent);
  padding-bottom: 20px;
  padding-top: 40px;
}

.bottom_sec {
  display: flex;
  flex-direction: row;
  align-items: center;
  justify-content: center;
  gap: 10px;
  width: 90%;
  max-width: 600px;
  background-color: #2c2c2c;
  border: 1px solid #444;
  border-radius: 20px;
  padding: 10px 15px;
  box-shadow: 0 5px 15px rgba(0, 0, 0, 0.5);
}

.bottom_sec input {
  flex: 1; 
  padding: 12px;
  background-color: #1e1e1e;
  border: 1px solid #444;
  border-radius: 10px;
  color: #ffffff;
  outline: none;
  font-size: 1rem;
}

.bottom_sec input:focus {
  border-color: #bb86fc;
}

.bottom_sec button {
  padding: 12px 20px;
  background-color: #bb86fc;
  color: #121212;
  border: none;
  border-radius: 10px;
  font-weight: bold;
  font-size: 1rem;
  cursor: pointer;
  transition: background-color 0.2s;
}

.bottom_sec button:disabled {
  background-color: #555;
  color: #888;
  cursor: not-allowed;
}
</style>