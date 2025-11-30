import json
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.models import Base, Category, Product


def load_json(path):
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def main():
    here = os.path.dirname(__file__)
    categories_path = os.path.join(here, 'categories.json')
    inventory_path = os.path.join(here, 'inventory.json')

    if not os.path.exists(categories_path) or not os.path.exists(inventory_path):
        print('Make sure categories.json and inventory.json are in the project root')
        return

    categories = load_json(categories_path)
    inventory = load_json(inventory_path)

    # Allow DATABASE_URL (e.g. postgres://user:pass@host:port/db) or fall back to sqlite file
    database_url = os.getenv('DATABASE_URL')
    if database_url:
        # normalize common postgres URL scheme to the one SQLAlchemy expects
        if database_url.startswith('postgres://'):
            database_url = database_url.replace('postgres://', 'postgresql://', 1)
        engine = create_engine(database_url, echo=False, future=True)
        print(f'Using DATABASE_URL: {database_url}')
    else:
        db_path = os.path.join(here, 'inventory.db')
        engine = create_engine(f'sqlite:///{db_path}', echo=False, future=True)
        print(f'Using sqlite database at {db_path}')

    # Create tables (safe to run multiple times)
    Base.metadata.create_all(bind=engine)

    Session = sessionmaker(bind=engine, future=True)
    with Session() as session:
        # Upsert categories (avoid duplicates on re-run)
        for c in categories:
            existing = session.get(Category, c['id'])
            if existing:
                existing.name = c['name']
                existing.description = c.get('description')
            else:
                cat = Category(id=c['id'], name=c['name'], description=c.get('description'))
                session.add(cat)

        session.flush()

        # Upsert products
        for p in inventory:
            existing = session.get(Product, p['id'])
            if existing:
                existing.name = p['name']
                existing.price = p['price']
                existing.stock = p['stock']
                existing.category_id = p.get('category_id')
            else:
                prod = Product(
                    id=p['id'],
                    name=p['name'],
                    price=p['price'],
                    stock=p['stock'],
                    category_id=p.get('category_id')
                )
                session.add(prod)

        session.commit()

    print('Migration complete')


if __name__ == '__main__':
    main()
