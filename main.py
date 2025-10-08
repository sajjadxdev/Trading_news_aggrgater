from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.templating import Jinja2Templates
from fastapi.requests import Request
import requests
import os
from typing import List, Optional
from pydantic import BaseModel
from datetime import datetime
import uvicorn
import os
from dotenv  import load_dotenv

load_dotenv()  # Load environment variables from .env file


app = FastAPI(title="CryptoPanic News API", version="2.1")

# CORS middleware for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, restrict to your domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Set up Jinja2 templates
templates = Jinja2Templates(directory="templates")

# Environment variable for CryptoPanic API key
CRYPTO_PANIC_TOKEN=os.getenv("CRYPTO_PANIC_TOKEN")

class NewsItem(BaseModel):
    title: str
    source: str
    url: str
    published_at: str
    summary: Optional[str] = None
    votes: Optional[int] = None
    currencies: List[str] = []

@app.get("/cryptonews", response_model=List[NewsItem])
async def get_crypto_news(
    limit: int = 20,
    currencies: Optional[str] = "BTC,ETH",
    page: int = 1,
    filter_kind: Optional[str] = "news"
):
    """Fetch news from CryptoPanic API with filters"""
    if not CRYPTO_PANIC_TOKEN:
        raise HTTPException(status_code=400, detail="CryptoPanic API token not configured")
    
    # Build API URL with parameters
    base_url = "https://cryptopanic.com/api/v1/posts/"
    params = {
        "auth_token": CRYPTO_PANIC_TOKEN,
        "currencies": currencies,
        "kind": filter_kind,
        "public": "true",
        "page": page,
        "limit": limit
    }
    
    try:
        response = requests.get(base_url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        
        news = []
        for post in data.get("results", []):
            source = post.get("source", {})
            news.append(NewsItem(
                title=post.get("title", ""),
                source=source.get("title", "CryptoPanic"),
                url=post.get("url", ""),
                published_at=post.get("published_at", ""),
                summary=(post.get("description", "")[:300] + "...") if post.get("description") else None,
                votes=post.get("votes", {}).get("positive", 0),
                currencies=[currency.get("code", "") for currency in post.get("currencies", [])]
            ))
        
        # Sort by votes or published_at
        news.sort(key=lambda x: x.votes or 0, reverse=True)
        return news
        
    except requests.RequestException as e:
        raise HTTPException(status_code=500, detail=f"Error fetching CryptoPanic news: {str(e)}")

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.utcnow().isoformat()}

@app.get("/")
async def serve_frontend(request: Request):
    """Serve the frontend HTML file"""
    return templates.TemplateResponse("index.html", {"request": request})

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)
