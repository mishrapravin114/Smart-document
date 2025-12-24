#!/bin/bash -x 
 docker run -it -p 8001:8000 --env-file ./slack-bot-env  sg-slack-bot python -u app/app.py
