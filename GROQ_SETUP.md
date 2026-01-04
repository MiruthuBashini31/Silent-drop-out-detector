# Groq API Setup Instructions

## Get Your API Key

1. Go to Groq Console: https://console.groq.com/
2. Sign up for a free account
3. Navigate to API Keys section
4. Click "Create API Key"
5. Copy the generated API key

## Configure Your Server

1. Open `server/.env` file
2. Replace with your actual Groq API key:
   ```
   GROQ_API_KEY=your_actual_groq_api_key_here
   PORT=5001
   ```

## Install Dependencies

```bash
cd server
npm install
```

## Start the Server

```bash
npm start
```

The server will run on http://localhost:5001

## Benefits of Groq

✅ **VERY FAST** - Extremely fast inference
✅ **FREE** - No billing required initially  
✅ **RELIABLE** - High uptime and availability
✅ **MODELS** - llama3-8b-8192, mixtral-8x7b available