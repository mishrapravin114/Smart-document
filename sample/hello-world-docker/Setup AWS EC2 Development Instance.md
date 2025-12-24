# Source: https://docs.google.com/document/d/16G6i3NKzJBME_YjGfEYq44sMW68S4cecsDGNVCMjmI8/edit?tab=t.0

# Setup AWS EC2 Development Instance

## Ubuntu | NGINX | LetsEncrypt | Docker

## Contents

[Overview	3](#overview)

[EC2 Instance	3](#ec2-instance)

[Sample Code	3](#sample-code)

[Step 1: Install and Configure Nginx Without SSL	4](#step-1:-install-and-configure-nginx-without-ssl)

[1\. Install Nginx	4](#1.-install-nginx)

[2\. Enable and Start Nginx	4](#2.-enable-and-start-nginx)

[3\. Verify Nginx is Running	4](#3.-verify-nginx-is-running)

[4\. Test Nginx in a Browser	4](#4.-test-nginx-in-a-browser)

[Step 2: Configure Nginx for Reverse Proxy (Without SSL)	5](#step-2:-configure-nginx-for-reverse-proxy-\(without-ssl\))

[1\. Create a New Nginx Configuration	5](#1.-create-a-new-nginx-configuration)

[2\. Add This Configuration	5](#2.-add-this-configuration)

[3\. Enable the Configuration	6](#3.-enable-the-configuration)

[4\. Test and Restart Nginx	6](#4.-test-and-restart-nginx)

[Step 3: Obtain Let's Encrypt SSL Certificates	7](#step-3:-obtain-let's-encrypt-ssl-certificates)

[1\. Install Certbot	7](#1.-install-certbot)

[2\. Request an SSL Certificate	7](#2.-request-an-ssl-certificate)

[Step 4: Update Nginx Configuration for SSL	8](#step-4:-update-nginx-configuration-for-ssl)

[1\. Edit the Nginx Configuration	8](#1.-edit-the-nginx-configuration)

[2\. Modify the Configuration for SSL	8](#2.-modify-the-configuration-for-ssl)

[3\. Restart Nginx	10](#3.-restart-nginx)

[Step 5: Set Up Auto-Renewal for SSL	11](#step-5:-set-up-auto-renewal-for-ssl)

[1\. Add a Cron Job for SSL Renewal	11](#1.-add-a-cron-job-for-ssl-renewal)

[2\. Test SSL Auto-Renewal	11](#2.-test-ssl-auto-renewal)

[Step 6: Run a Simple Flask App in Docker (Always Mode)	12](#step-6:-run-a-simple-flask-app-in-docker-\(always-mode\))

[1\. Create a Simple Flask App	12](#1.-create-a-simple-flask-app)

[2\. Create a Dockerfile	12](#2.-create-a-dockerfile)

[3\. Build and Run the Flask App in Docker	13](#3.-build-and-run-the-flask-app-in-docker)

[4\. Verify the Flask App is Running	13](#4.-verify-the-flask-app-is-running)

[Release History	14](#release-history)

## **Overview** {#overview}

This guide provides a step-by-step approach to setting up **Nginx** as a reverse proxy for multiple applications running in Docker containers and securing it with **Let's Encrypt SSL certificates**. The key steps involve:

1. Installing and configuring **Nginx** to work without SSL on **port 80**.  
2. Using **Certbot** to obtain SSL certificates (which requires Nginx to be running on port 80).  
3. Updating the Nginx configuration to enable HTTPS using the obtained certificates.  
4. Setting up automatic SSL renewal.  
5. Running a simple **Flask Docker app** that restarts on system reboot.

## **EC2 Instance** {#ec2-instance}

* AMI ID: ami-00bb6a80f01f03502  
* AMI Name: ubuntu/images/hvm-ssd-gp3/ubuntu-noble-24.04\-amd64-server-20250115  
* t2.micro  
* Python: 3.12.3  
* Create an elastic IP and associate it with the instance  
* Add an A record in the DNS server. For example: bot-dev.your-domain.com 13.126.44.3

## 

## **Sample Code** {#sample-code}

[https://dev.azure.com/your-org/your-project/\_git/smart-document?path=/sample/hello-world-docker](https://dev.azure.com/your-org/your-project/_git/smart-document?path=/sample/hello-world-docker)

![][image1]

## **Step 1: Install and Configure Nginx Without SSL** {#step-1:-install-and-configure-nginx-without-ssl}

### **1\. Install Nginx** {#1.-install-nginx}

```
sudo apt update && sudo apt upgrade -y
sudo apt install -y nginx
```

### **2\. Enable and Start Nginx** {#2.-enable-and-start-nginx}

```
sudo systemctl enable nginx
sudo systemctl start nginx
```

### **3\. Verify Nginx is Running** {#3.-verify-nginx-is-running}

```
sudo systemctl status nginx
```

### **4\. Test Nginx in a Browser** {#4.-test-nginx-in-a-browser}

Open your **EC2 Public IP** in a browser:

```
http://<EC2_PUBLIC_IP>
```

If you see the **default Nginx welcome page**, the installation is successful.

## **Step 2: Configure Nginx for Reverse Proxy (Without SSL)** {#step-2:-configure-nginx-for-reverse-proxy-(without-ssl)}

### **1\. Create a New Nginx Configuration** {#1.-create-a-new-nginx-configuration}

```
sudo nano /etc/nginx/sites-available/bot-dev.your-domain.com
```

### **2\. Add This Configuration** {#2.-add-this-configuration}

```
server {
    listen 80;
    server_name bot-dev.your-domain.com;

    # Reverse Proxy for /app1 → Docker app running on port 8000
    location /app1/ {
        proxy_pass http://localhost:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        rewrite ^/app1(/.*)$ /$1 break;  # Remove /app1 before forwarding
    }

    # Reverse Proxy for /app2 → Docker app running on port 8001
    location /app2/ {
        proxy_pass http://localhost:8001/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        rewrite ^/app2(/.*)$ /$1 break;  # Remove /app2 before forwarding
    }

    # Logging (Optional for Debugging)
    access_log /var/log/nginx/bot-dev.your-domain.com.access.log;
    error_log /var/log/nginx/bot-dev.your-domain.com.error.log;
}
```

### **3\. Enable the Configuration** {#3.-enable-the-configuration}

```
sudo ln -s /etc/nginx/sites-available/bot-dev.your-domain.com /etc/nginx/sites-enabled/
```

### **4\. Test and Restart Nginx** {#4.-test-and-restart-nginx}

```
sudo nginx -t  # Test configuration
sudo systemctl restart nginx  # Restart Nginx
```

## 

## **Step 3: Obtain Let's Encrypt SSL Certificates** {#step-3:-obtain-let's-encrypt-ssl-certificates}

### **1\. Install Certbot** {#1.-install-certbot}

```
sudo apt install -y certbot python3-certbot-nginx
```

### **2\. Request an SSL Certificate** {#2.-request-an-ssl-certificate}

```
sudo certbot certonly --nginx -d bot-dev.your-domain.com 
```

 

## 

## **Step 4: Update Nginx Configuration for SSL** {#step-4:-update-nginx-configuration-for-ssl}

### **1\. Edit the Nginx Configuration** {#1.-edit-the-nginx-configuration}

```
sudo nano /etc/nginx/sites-available/bot-dev.your-domain.com
```

### **2\. Modify the Configuration for SSL** {#2.-modify-the-configuration-for-ssl}

```
server {
    listen 80;
    server_name bot-dev.your-domain.com;
    # Redirect all HTTP traffic to HTTPS
    return 301 https://$host$request_uri;
}

server {
    listen 443 ssl;
    server_name bot-dev.your-domain.com;
    # SSL Certificates (Generated by Certbot)
    ssl_certificate /etc/letsencrypt/live/bot-dev.your-domain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/bot-dev.your-domain.com/privkey.pem;

    # SSL Security Settings
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # Enable HSTS (HTTP Strict Transport Security)
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

    # Reverse Proxy for /app1 → Docker app on port 8000
    location /app1/ {
        proxy_pass http://localhost:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        rewrite ^/app1(/.*)$ /$1 break;  # Remove /app1 before forwarding
    }

    # Reverse Proxy for /app2 → Docker app on port 8001
    location /app2/ {
        proxy_pass http://localhost:8001/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        rewrite ^/app2(/.*)$ /$1 break;  # Remove /app2 before forwarding
    }

    # Logging (Optional for Debugging)
    access_log /var/log/nginx/bot-dev.your-domain.com.access.log;
    error_log /var/log/nginx/bot-dev.your-domain.com.error.log;
}
```

### **3\. Restart Nginx** {#3.-restart-nginx}

```
sudo nginx -t  # Test configuration
sudo systemctl restart nginx  # Restart Nginx
```

 

## 

## **Step 5: Set Up Auto-Renewal for SSL** {#step-5:-set-up-auto-renewal-for-ssl}

### **1\. Add a Cron Job for SSL Renewal** {#1.-add-a-cron-job-for-ssl-renewal}

```
sudo crontab -e
```

Add this line:

```
0 3 * * * certbot renew --quiet && systemctl reload nginx
```

### **2\. Test SSL Auto-Renewal** {#2.-test-ssl-auto-renewal}

```
sudo certbot renew --dry-run
```

---

## **Step 6: Run a Simple Flask App in Docker (Always Mode)** {#step-6:-run-a-simple-flask-app-in-docker-(always-mode)}

### **1\. Create a Simple Flask App** {#1.-create-a-simple-flask-app}

```
mkdir flask-app && cd flask-app
nano app.py
```

Add the following content:

```py
from flask import Flask
app = Flask(__name__)

@app.route('/')
def home():
    return "Hello from Flask inside Docker!"

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
```

### **2\. Create a Dockerfile** {#2.-create-a-dockerfile}

```
nano Dockerfile
```

Add the following:

```
FROM python:3.9
WORKDIR /app
COPY app.py /app/
RUN pip install flask
CMD ["python", "app.py"]
```

### **3\. Build and Run the Flask App in Docker** {#3.-build-and-run-the-flask-app-in-docker}

```
docker build -t flask-app .
docker run -d --restart always -p 8000:5000 --name flask-app flask-app
```

### **4\. Verify the Flask App is Running** {#4.-verify-the-flask-app-is-running}

```
docker ps
curl http://localhost:8000
```

Now, your Flask app will automatically restart on system reboot and is accessible via `http://bot-dev.your-domain.com/app1/`. 

# Release History {#release-history}

| Version / Date | Author | Comments |
| :---- | :---- | :---- |
| Draft 1 / Feb-15-2025 | Developer | Draft release based on actual deployment |

[image1]: <data:image/png;base64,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>