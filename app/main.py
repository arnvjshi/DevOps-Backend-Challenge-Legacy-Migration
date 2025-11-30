import os
import sys
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

# Ensure project root is on path so we can import lib.py
ROOT = os.path.dirname(os.path.dirname(__file__))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from app.models import Product, Category
from lib import calculate_price

DB_URL = os.getenv('DATABASE_URL', f'sqlite:///{os.path.join(ROOT, "inventory.db")}')

engine = create_engine(DB_URL, future=True)
SessionLocal = sessionmaker(bind=engine, future=True)

app = FastAPI()


class OrderRequest(BaseModel):
    product_id: int
    quantity: int


@app.get('/api/products')
def get_products():
    with SessionLocal() as session:
        stmt = select(Product, Category).join(Category, Product.category_id == Category.id)
        results = session.execute(stmt).all()
        products = []
        for prod, cat in results:
            products.append({
                'id': prod.id,
                'name': prod.name,
                'price': prod.price,
                'stock': prod.stock,
                'category': {'id': cat.id, 'name': cat.name}
            })
        return products


@app.post('/api/order')
def place_order(order: OrderRequest):
    with SessionLocal() as session:
        prod = session.get(Product, order.product_id)
        if prod is None:
            raise HTTPException(status_code=404, detail='Product not found')
        if order.quantity <= 0:
            raise HTTPException(status_code=400, detail='Quantity must be > 0')
        if prod.stock < order.quantity:
            raise HTTPException(status_code=400, detail='Insufficient stock')

        total_price = calculate_price(prod.id, order.quantity, prod.price)

        # Update stock
        prod.stock = prod.stock - order.quantity
        session.add(prod)
        session.commit()

        return {'product_id': prod.id, 'quantity': order.quantity, 'total_price': total_price}
