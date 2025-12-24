# Task Genius Sample Code

## Set the API Keys
Add the following line to `.bash_profile`:

```
export OPENAI_API_KEY=...
```

Contact your administrator to obtain the key.

## Installation

### Set Up Your Virtual Environment

```
% python3.12 -m venv .venv
```

### Activate the Environment

```
% source .venv/bin/activate
```

### Install Python Modules

```
% pip install -r requirements.txt
```

### Run the Sample CLI Chatbot

```
% python task-genius-chat-bot-cli.py
```

### Run the Jupyter Module and Load the Notebook

```
% python -m notebook
```

Note the server address displayed in the console and use your browser to access the notebook. For example:

```
http://localhost:8888/tree?token=4d87eb5dabd461f6c27940bb92a4774a453fc16a3b3059d4
```

- Open the file `Task Genius Chatbot.ipynb` in Jupyter.
- Run all the cells. A chatbot interface should appear at the bottom.

### Server-Sent Events - Sample Code

#### Run the FastAPI Server

```
python streaming-chat-server.py
```

#### Open the Chat Client

Open the file `chat-client.html` in a browser to view streaming messages.
