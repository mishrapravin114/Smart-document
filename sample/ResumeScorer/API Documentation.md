API Documentation

POST /api/v1/run/{flow\_id}?sync=false  
**cURL \-**   
curl \--location 'http://localhost:7860/api/v1/run/24e5a5ed-d754-4062-ab17-30c4a73ed341?sync=false' \\  
\--header 'Content-Type: application/json' \\  
\--header 'x-api-key: your-api-key-here' \\  
\--data '{  
  "TextInput-G2BK9": {  
    "value": "anime chatbot",  
    "output\_type": "text",  
    "input\_type": "text"  
  }  
}'

**Response \-** {  
    "task\_id": "61533130-328a-4ca6-9809-e5b92614edc7",  
    "message": "Your flow is now running in the background. You can check its progress using the status URL provided.",  
    "task\_url": "http://localhost:7860/api/v1/task/61533130-328a-4ca6-9809-e5b92614edc7"  
}

**Polling endpoint \-**   
GET [http://localhost:7860/api/v1/task/c0bae646-7caf-407c-a156-5fa6a7a598a7](http://localhost:7860/api/v1/task/c0bae646-7caf-407c-a156-5fa6a7a598a7)  
**Headers:**  
X-api-key: your-api-key-here  
**Response**  
**If the task is still running:**  
{  
  "task\_id": "61533130-328a-4ca6-9809-e5b92614edc7",  
  "status": "RUNNING",  
  "result": null,  
  "error": null,  
  "created\_at": "2025-07-10T13:22:58.950081",  
  "updated\_at": "2025-07-10T13:24:46.425170",  
  "flow\_id": "24e5a5ed-d754-4062-ab17-30c4a73ed341",  
  "user\_id": "0e3c0a43-8690-473b-b304-af81e9e87a7c"  
}  
**If the task is completed:**  
{  
  "task\_id": "61533130-328a-4ca6-9809-e5b92614edc7",  
  "status": "COMPLETED",  
  "result": { ... }, // Final output  
  "error": null,  
  "created\_at": "2025-07-10T13:22:58.950081",  
  "updated\_at": "2025-07-10T13:24:46.425170",  
  "flow\_id": "24e5a5ed-d754-4062-ab17-30c4a73ed341",  
  "user\_id": "0e3c0a43-8690-473b-b304-af81e9e87a7c"  
}