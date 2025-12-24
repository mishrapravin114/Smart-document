<script>
import { ref } from 'vue'
import ChatBot from './components/ChatBot.vue'

export default {
  components: {
    ChatBot
  },
  setup() {
    const chatbotVisible = ref(false)
    const drawerWidth = ref(420)

    const toggleChatbot = () => {
      chatbotVisible.value = !chatbotVisible.value
    }

    const closeChatbot = () => {
      if (chatbotVisible.value) {
        chatbotVisible.value = false
      }
    }

    return {
      chatbotVisible,
      toggleChatbot,
      closeChatbot,
      drawerWidth,
    }
  },
}
</script>

<template>
  <v-app>
    <v-app-bar app color="primary" dark>
      <v-toolbar-title>SASS</v-toolbar-title>
      <v-spacer></v-spacer>
      <v-btn @click="toggleChatbot">
        <v-icon>mdi-chat</v-icon>
      </v-btn>
    </v-app-bar>

    <v-main>
      <v-container>
        <!-- Add any main content here -->
      </v-container>
    </v-main>

    <div class="chatbot-wrapper">
      <v-navigation-drawer
        v-model="chatbotVisible"
        location="right"
        :width="drawerWidth"
        class="chatbot-panel"
        permanent
      >
        <ChatBot />
      </v-navigation-drawer>
    </div>
  </v-app>
</template>

<style scoped>
.chatbot-wrapper {
  position: relative;
}

.logo {
  height: 6em;
  padding: 1.5em;
  will-change: filter;
  transition: filter 300ms;
}
.logo:hover {
  filter: drop-shadow(0 0 2em #646cffaa);
}
.logo.vue:hover {
  filter: drop-shadow(0 0 2em #42b883aa);
}

.chatbot-panel {
  min-width: 420px;
}
</style>
