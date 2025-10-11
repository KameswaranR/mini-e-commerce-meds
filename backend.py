from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
import requests

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

STYLITICS_API_URL = "https://widget-api.stylitics.com/api/outfits"

@app.get("/", response_class=HTMLResponse)
def home():
    return '<a href="/static/search.html">🛍 Go to Search Page</a>'

@app.get("/get_outfits")
def get_outfits(item_number: str = Query(..., description="Product SKU or ID")):
    """Fetch top 3 outfit recommendations from Stylitics API"""
    params = {
        "username": "jcrewfactory",
        "item_number": item_number,
        "max": 3,
        "total": 3,
        "return_object": "true"
    }

    try:
        response = requests.get(STYLITICS_API_URL, params=params)
        if response.status_code != 200:
            return JSONResponse({"error": "Failed to fetch outfit recommendations"}, status_code=500)

        data = response.json()

        # Flatten products in outfits into a list for easier frontend display
        products = []
        for outfit in data.get("outfits", []):
            products.extend(outfit.get("items", []))

        if not products:
            return JSONResponse({"error": "No products found"}, status_code=404)

        return JSONResponse(products)

    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
