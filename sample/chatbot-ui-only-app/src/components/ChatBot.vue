<script>
import { ref } from 'vue'

export default {
  name: 'ChatBot',
  setup() {
    const messages = ref([
      { id: 1, text: 'Hello! How can I help you today?', isBot: true }
    ])
    const newMessage = ref('')

    const sendMessage = () => {
      if (newMessage.value.trim()) {
        messages.value.push({
          id: messages.value.length + 1,
          text: newMessage.value,
          isBot: false
        })
        // Here you would typically make an API call to get the bot's response
        // For now, we'll just echo a simple response
        setTimeout(() => {
          messages.value.push({
            id: messages.value.length + 1,
            text: "I received your message. This is a placeholder response.",
            isBot: true
          })
        }, 1000)
        newMessage.value = ''
      }
    }

    const handleEnter = (event) => {
      if (event.shiftKey) {
        // Allow new line
        return;
      } else {
        // Prevent default behavior and send message
        event.preventDefault();
        sendMessage();
      }
    }

    const copyMessage = (text) => {
      navigator.clipboard.writeText(text)
      alert('Message copied to clipboard!')
    }

    const thumbsUp = (id) => {
      alert(`Thumbs up for message ID: ${id}`)
    }

    const thumbsDown = (id) => {
      alert(`Thumbs down for message ID: ${id}`)
    }

    return {
      messages,
      newMessage,
      sendMessage,
      handleEnter,
      copyMessage,
      thumbsUp,
      thumbsDown
    }
  }
}
</script>

<template>
  <div class="chatbot-container">
    <div class="chatbot-header">
      Chat Bot
    </div>

    <div class="flex-grow-1 message-container">
      <div class="messages">
        <div v-for="message in messages" :key="message.id" :class="message.isBot ? 'bot-message' : 'user-message'">
          <div class="message-text">
            {{ message.text }}
          </div>
          <div v-if="message.isBot" class="icon-container">
            <v-icon @click="copyMessage(message.text)" class="icon">mdi-content-copy</v-icon>
            <v-icon @click="thumbsUp(message.id)" class="icon">mdi-thumb-up</v-icon>
            <v-icon @click="thumbsDown(message.id)" class="icon">mdi-thumb-down</v-icon>
          </div>
        </div>
      </div>
    </div>
    <div class="message-input d-flex align-center">
      <v-textarea
        v-model="newMessage"
        placeholder="Type your message..."
        @keyup.enter="handleEnter"
        hide-details
        density="compact"
        variant="outlined"
        class="flex-grow-1"
        color="grey"
        auto-grow
        rows="1"
      ></v-textarea>
      <v-btn color="primary" class="ml-2" @click="sendMessage">
        <v-icon>mdi-send</v-icon>
      </v-btn>
    </div>
  </div>
</template>

<style scoped>
.chatbot-container {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.chatbot-header {
  background-color: #EEE;
  padding: 16px;
  text-align: left;
}

.message-container {
  overflow-y: auto;
  max-height: calc(100vh - 180px);
  min-width: 300px;
  min-height: 400px;
}

.messages {
  display: flex;
  flex-direction: column;
}

.bot-message {
  align-self: flex-start;
  max-width: 80%;
  background-color: transparent;
  border: none;
  margin-left: 10px;
}

.user-message {
  align-self: flex-end;
  max-width: 80%;
  text-align: right;
  background-color: #e3f2fd;
  margin-right: 10px;
  border-radius: 8px;
  padding: 8px;
  display: flex;
  justify-content: flex-end;
}

.message-text {
  padding: 8px;
}

.icon-container {
  display: flex;
  margin-top: 5px; /* Space between message and icons */
  margin-left:10px
}

.icon {
  color: #777; /* Set icon color */
  cursor: pointer; /* Change cursor to pointer */
  margin-right: 10px; /* Space between icons */
  font-size: 0.75rem; /* Reduce size by 50% (from 1rem to 0.75rem) */
}

.message-input {
  display: flex;
  padding: 16px;
  background-color: #fff;
  border-top: 1px solid #e0e0e0;
}
</style> 