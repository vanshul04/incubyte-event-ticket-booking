# Deployment Guide

This project can be deployed easily to cloud platform hosting services like **Render** or **Railway** since the backend serves the frontend static SPA page automatically.

---

## Prerequisites
1. Initialize git in your project directory (if not already done):
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   ```
2. Create a repository on GitHub, push this code to it:
   ```bash
   git remote add origin <your-github-repo-url>
   git branch -M main
   git push -u origin main
   ```

---

## Option 1: Deploy to Render (Recommended Free/Low Cost)

Render natively supports hosting Python applications:

1. Sign up/Log in at **[render.com](https://render.com/)**.
2. Click **New** -> **Web Service**.
3. Connect your GitHub repository.
4. Set the following configurations:
   - **Name**: `antigravity-tickets` (or any custom name)
   - **Environment**: `Python`
   - **Region**: Select the closest region
   - **Branch**: `main`
   - **Build Command**: 
     ```bash
     pip install -r requirements.txt
     ```
   - **Start Command**: 
     ```bash
     uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT
     ```
5. Click **Deploy Web Service**. Render will build the container, install packages, and expose the app with an automatic HTTPS URL.

---

## Option 2: Deploy to Railway

Railway auto-detects python configurations and deploys instantly:

1. Sign up/Log in at **[railway.app](https://railway.app/)**.
2. Click **New Project** -> **Deploy from GitHub repo**.
3. Select your repository.
4. Click **Variables** and verify a default port is mapped.
5. Railway will automatically detect the `requirements.txt` and start command. If you need to override the start command, go to **Settings** -> **Start Command** and paste:
   ```bash
   uvicorn backend.app.main:app --host 0.0.0.0 --port $PORT
   ```
6. Generate a Domain in **Settings** -> **Domains** to get your public link.

---

## Option 3: Containerized Deployment via Docker

If the Docker daemon is running, you can run the app locally inside a container:

1. Start your Docker Desktop app.
2. Run Compose to build and start:
   ```bash
   docker compose up --build -d
   ```
3. Visit **`http://localhost:8000`** in your browser.
