from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, field_validator
from db import restaurant_details, menuItems


app = FastAPI()
customer_details = []
cart_details = []


class customer_registration(BaseModel):
    cus_id: int = 0
    cus_name: str = Field(min_length=1, max_length=50)
    cus_mobile: int
    cus_address: str

    @field_validator("cus_mobile")
    @classmethod
    def validate_mobile(cls, value):
        value = str(value)
        if len(value)<=9:
            raise ValueError("Mobile number should be in 9 digits")
        return value

@app.get('/')
async def home():
    return "Welcome Food Delivery."

@app.post('/register')
async def customer_register(register:customer_registration):
    data = register.model_dump()
    last_id = [cus["cus_id"] for cus in customer_details]
    for customer in customer_details:
        if data["cus_id"] == customer["cus_id"]:
            raise HTTPException(status_code=409, detail=f"Customer ID already exists. Please use the next available ID: {last_id[-1]}")
        elif data["cus_mobile"] == customer["cus_mobile"]:
            raise HTTPException(status_code=409, detail=f" Mobile Number already exists. no duplications.")
    if data["cus_address"] == '':
        raise HTTPException(status_code=422, detail=f"Customer should enter proper valid address, It should not be Empty.")
    customer_details.append(data)
    return {
        'message': "Succesfully Added Customer details",
        'Details': data,
    }

@app.get('/customer')
async def all_cutsomer():
    return customer_details

@app.get("/customer/{customer_id}")
async def get_customer(customer_id: int):

    for customer in customer_details:
        if customer["cus_id"] == customer_id:
            return {
                "id": customer["cus_id"],
                "name": customer["cus_name"],
                "mobile": customer["cus_mobile"],
                "address": customer["cus_address"]
            }
    return {"message": "Please provide a valid customer ID"}

@app.get('/resturant')
async def get_resturant(cuisine: str = None, is_open: bool = None):
    resturant = restaurant_details
    if cuisine:
        resturant = [res for res in resturant if res["cuisine"].lower() == cuisine.lower()]

    if is_open is not None:
        resturant = [res for res in resturant if res["open"] == is_open] 

    return {
        "total_resturants": len(resturant),
        "res": resturant
    }

@app.get('/resturant/{restaurant_id}/menu')
async def get_resturant_menu(
    restaurant_id: int,
    food_type: str,
    available: str
):
    restaurant = next((res for res in restaurant_details if res["restaurant_id"] == restaurant_id), None)
    if restaurant is None:
        raise HTTPException (status_code=409, detail=f"Restaurant ID {restaurant_id} is NOT FOUND.")
    menu = [item for item in menuItems if item["restaurant_id"] == restaurant_id]

    if food_type:
        if food_type.lower() not in ["veg", "non-veg"]:
            raise HTTPException(status_code=404, detail="Food type must be veg or non-veg")
        menu = [item for item in menu if item["type"].lower() == food_type.lower()]

    if available is None:
        menu = [
            item for item in menu
            if item["available"] == available
        ]
    
    return {
        "restaurant_id": restaurant_id,
        "restaurant_name": restaurant["name"],
        "total_items": len(menu),
        "menu": menu
    }

@app.get('/cart/{customer_id}')
async def get_cart(customer_id):
    pass



