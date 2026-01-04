# Gemini API Setup Instructions

## Get Your API Key

1. Go to Google AI Studio: https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Copy the generated API key

## Configure Your Server

1. Open `server/.env` file
2. Replace the dummy key with your real API key:
   ```
   GEMINI_API_KEY=your_actual_api_key_here
   PORT=5000
   ```

## Start the Server

```bash
cd server
npm start
```

The server will run on http://localhost:5000