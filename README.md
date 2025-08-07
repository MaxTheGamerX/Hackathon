# FastAPI Webhook + Document Upload Backend

## 🛠️ Features

- Webhook Endpoint: `/webhook`
- Document Upload Endpoint: `/upload`
- CORS Enabled for All Origins
- Environment Variables via `.env`

## 🚀 Running Locally

1. Install dependencies:

```
pip install -r requirements.txt
```

2. Create a `.env` file:

```
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_ENVIRONMENT=your_pinecone_env_here
```

3. Run the server:

```
uvicorn main:app --reload
```

4. (Optional) Use ngrok to expose local server for webhook testing:

```
ngrok http 8000
```

## 🔗 Webhook URL

Once ngrok is running, submit the following as your Webhook URL:

```
https://<your-ngrok-id>.ngrok.io/webhook
```

---

## 📦 Submitting to Hackathon

- Include all these files in a zip.
- Keep the ngrok session active during judging.
- Test `/upload` for document ingestion.