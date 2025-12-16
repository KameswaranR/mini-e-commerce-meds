from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
import requests

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

WALGREENS_API_URL = "https://www.walgreens.com/productapi/v1/products"


@app.get("/", response_class=HTMLResponse)
def home():
    return '<a href="/static/search.html">🛍 Go to Search Page</a>'


from fastapi import FastAPI, Query
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
import requests

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"), name="static")

WALGREENS_API_URL = "https://www.walgreens.com/productapi/v1/products"

@app.get("/", response_class=HTMLResponse)
def home():
    return '<a href="/static/search.html">🛍 Go to Search Page</a>'

@app.get("/get_products")
def get_products(
    sku_ids: list[str] = Query(..., description="One or more Walgreens SKU IDs")
):
    """
    Fetch Walgreens product details using ONLY skuId.
    Returns rating, price, inventory, images, size, description, etc.
    """
    results = []

    for sku_id in sku_ids:
        try:
            response = requests.get(WALGREENS_API_URL, params={"skuId": sku_id}, timeout=10)
            response.raise_for_status()
            data = response.json()

            product_info = data.get("productInfo", {})
            price_info = data.get("priceInfo", {})
            inventory = data.get("inventory", {})
            prod_details = data.get("prodDetails", {})

            # Extract rating
            rating = None
            review_count = None
            for section in prod_details.get("section", []):
                if "reviews" in section:
                    rating = section["reviews"].get("overallRating")
                    review_count = section["reviews"].get("reviewCount")
                    break  # Take first reviews section

            # Extract description
            description = None
            for section in prod_details.get("section", []):
                if "description" in section:
                    description = section["description"].get("quickView")
                    break

            results.append({
                "skuId": sku_id,
                "title": product_info.get("title"),
                "brand": product_info.get("brandName"),
                "productType": product_info.get("productType"),
                "category": product_info.get("tier3Category"),
                "price": {
                    "regular": price_info.get("regularPrice"),
                    "sale": price_info.get("salePrice"),
                    "savings": price_info.get("savings"),
                },
                "rating": {
                    "score": rating,
                    "count": review_count,
                },
                "availability": {
                    "inStock": inventory.get("addToCartEnable"),
                    "shipAvailable": inventory.get("shipAvailable"),
                    "pickupAvailable": inventory.get("pickupAvailable"),
                },
                "images": {
                    "main": product_info.get("productImageUrl"),
                    "zoom": product_info.get("zoomImageUrl"),
                },
                "size": product_info.get("sizeCount"),
                "description": description,
            })

        except Exception as e:
            continue  # Skip SKUs that fail

    if not results:
        return JSONResponse({"error": "No products found"}, status_code=404)

    return results
