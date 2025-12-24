<template>
  <v-app>
    <v-container fluid class="pa-0 resizable-container">
      <v-row no-gutters>
        <v-col cols="6" class="main-content">
          <v-card flat class="main-message">
            <v-card-title class="headline">Chat with me!</v-card-title>
          </v-card>
        </v-col>
        <v-col cols="6" class="side-panel resizable">
          <v-toolbar color="#f5f5f5" light>
            <v-toolbar-title>Chatbot</v-toolbar-title>
          </v-toolbar>
          <v-list class="chat-messages">
            <v-list-item v-for="(message, index) in messages" :key="index">
              <v-list-item-content>
                <v-list-item-title v-if="message.type === 'user'" class="user-msg">
                  {{ message.text }}
                </v-list-item-title>
                <v-list-item-title v-else class="bot-msg">
                  <span class="bot-msg-content">{{ message.text }}</span>
                  <div class="message-icons">
                    <v-icon class="icon-style small-icon" @click="copyMessage(message.text)">mdi-content-copy</v-icon>
                    <v-icon class="icon-style small-icon" @click="rateMessage('up', index)">mdi-thumb-up</v-icon>
                    <v-icon class="icon-style small-icon" @click="rateMessage('down', index)">mdi-thumb-down</v-icon>
                  </div>
                </v-list-item-title>
              </v-list-item-content>
            </v-list-item>
          </v-list>
          <v-text-field
            v-model="newMessage"
            label="Type a message"
            @keyup.enter="sendMessage"
            append-icon="mdi-send"
            @click:append="sendMessage"
            class="fixed-input"
          ></v-text-field>
        </v-col>
      </v-row>
    </v-container>
  </v-app>
</template>

<script>
export default {
  data() {
    return {
      newMessage: '',
      messages: [
        { type: 'user', text: 'This is sample chat' },
        { type: 'bot', text: 'Hello! It sure is. 😊 How can I assist you today?' },
        { type: 'user', text: 'Tell me a joke' },
        { type: 'bot', text: "Sure! Here’s one for you: Why don’t skeletons fight each other? Because they don’t have the guts. 😄💀" }
      ]
    };
  },
  methods: {
    sendMessage() {
      if (this.newMessage.trim() !== '') {
        this.messages.push({ type: 'user', text: this.newMessage });
        this.generateBotResponse(this.newMessage);
        this.newMessage = '';
      }
    },
    generateBotResponse(userMessage) {
      const responses = {
        'hello': 'Hello there! How can I assist you?',
        'joke': 'Why don’t scientists trust atoms? Because they make up everything! 😂'
      };
      const key = Object.keys(responses).find(k => userMessage.toLowerCase().includes(k));
      const botMessage = key ? responses[key] : 'I am here to assist you with anything you need!';
      this.messages.push({ type: 'bot', text: botMessage });
    },
    copyMessage(text) {
      navigator.clipboard.writeText(text);
      alert('Message copied to clipboard!');
    },
    rateMessage(type, index) {
      alert(`You rated message ${index + 1} with a thumbs ${type}`);
    }
  }
};
</script>

<style scoped>
body {
  background-color: #ffffff;
  color: #333333;
  font-family: 'Arial', sans-serif;
}

.main-content {
  background-color: #f9f9f9;
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
  text-align: center;
  color: #333333;
}

.main-message {
  background-color: #ffffff;
  padding: 20px;
  border-radius: 10px;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.side-panel {
  background-color: #f5f5f5;
  height: 100vh;
  border-left: 1px solid #ddd;
  display: flex;
  flex-direction: column;
  position: relative;
  resize: horizontal;
  overflow: hidden;
  min-width: 250px;
  max-width: 500px;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding-bottom: 60px;
  padding: 10px;
}

.fixed-input {
  position: absolute;
  bottom: 0;
  left: 0;
  right: 0;
  background-color: #ffffff;
  border-top: 1px solid #ddd;
  color: #333333;
}

.user-msg {
  text-align: right;
  background-color: #e0f7fa;
  padding: 10px;
  margin: 4px;
  border-radius: 12px;
  font-weight: bold;
  color: #333333;
}

.bot-msg {
  text-align: left;
  padding: 8px;
  margin: 4px;
  background: none;
  border: none;
  color: #333333;
  word-wrap: break-word;
  white-space: normal;
}

.message-icons {
  display: flex;
  gap: 5px;
  margin-top: 5px;
  justify-content: flex-start;
}

.icon-style {
  color: #777;
  cursor: pointer;
}

.small-icon {
  font-size: 75%;
}

.resizable-container {
  display: flex;
  flex-direction: row;
  height: 100vh;
}

.resizable {
  resize: horizontal;
  overflow: auto;
  min-width: 250px;
  max-width: 500px;
}
</style>
