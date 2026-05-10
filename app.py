
from calculate_map_cost.shipping import calculate_map_shipping
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # allow all origins
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ShippingRequest(BaseModel):
    origin_lat: float
    origin_lon: float

    dest_lat: Optional[float] = None
    dest_lon: Optional[float] = None
    dest_address: Optional[str] = None


@app.post("/calculate-shipping")
def calculate_shipping(payload: ShippingRequest):
    return calculate_map_shipping(
        origin_lat=payload.origin_lat,
        origin_lon=payload.origin_lon,
        dest_lat=payload.dest_lat,
        dest_lon=payload.dest_lon,
        dest_address=payload.dest_address
    )



class GenerateRequest(BaseModel):
    image_url: str


@app.post("/generate-leather")
def generate_leather(payload: GenerateRequest):
    if not payload.image_url:
        raise HTTPException(status_code=400, detail="Missing image_url")

    return generate_leather_image_by_url(
        image_url=payload.image_url
    )


from ai_generate.leather_ai import generate_leather_image_by_url


@app.post("/generate-leather")
def generate_leather(payload: GenerateRequest):
    if not payload.image_url:
        raise HTTPException(status_code=400, detail="Missing image_url")

    return generate_leather_image_by_url(payload.image_url)