from fastapi import FastAPI
import uvicorn
import threading
from bot.telegram_bot import run_bot

app = FastAPI()

@app.on_event("startup")
async def startup_event():
    # Run the Telegram bot in a separate thread
    threading.Thread(target=run_bot, daemon=True).start()

@app.get("/")
async def read_root():
    return {"message": "Telescope bot is running"}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)
