# SmartBasket

Smart weekly grocery list generator for Israeli families. Tracks purchase history, predicts your next basket, and compares prices across 3 supermarket chains.

## Quick Start

```bash
git clone <repo>
cd SmartBasket
cp .env.example .env
docker-compose up
```

- Frontend: http://localhost:3000
- Backend API: http://localhost:5000/api/health
- MongoDB: localhost:27017

## Features

- **Auth**: Register/login with JWT, household sharing
- **Basket Management**: Build baskets from scratch or from templates (couple / small family / large family)
- **Prediction Engine**: After 3 saved baskets, predicts your next basket with confidence scores
- **Price Comparison**: Compare full basket cost across Shufersal, Rami Levy, Osher Ad

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | React 18, Vite, TypeScript, Tailwind CSS, RTL Hebrew |
| Backend | Flask, PyMongo, PyJWT, bcrypt |
| Database | MongoDB 7 |
| Infrastructure | Docker Compose |

## Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `MONGO_URI` | MongoDB connection string | `mongodb://mongo:27017/smartbasket` |
| `JWT_SECRET` | JWT signing secret | — (required, change in prod) |
| `FLASK_ENV` | Flask environment | `development` |
| `FLASK_DEBUG` | Enable debug mode | `1` |

## API Reference

### Auth
- `POST /api/auth/register` — `{email, password}` → `{token, user}`
- `POST /api/auth/login` — `{email, password}` → `{token, user}`
- `GET /api/auth/me` — requires Bearer token → `{user}`
- `POST /api/auth/join-household` — `{household_id}` → join existing household

### Products (no auth)
- `GET /api/products?q=חלב&limit=10` — search products
- `GET /api/products/:id` — single product

### Baskets (auth required)
- `POST /api/baskets` — `{items: [{product_id, quantity}], save: true}` → basket
- `GET /api/baskets` — list household baskets
- `GET /api/baskets/templates` — 3 template baskets (no auth)
- `GET /api/baskets/:id` — basket detail
- `DELETE /api/baskets/:id`
- `PATCH /api/baskets/:id/items` — `{product_id, quantity}` upsert
- `DELETE /api/baskets/:id/items/:product_id`
- `POST /api/baskets/:id/save` — promote draft → saved

### Predictions (auth required)
- `GET /api/predictions/next` — predicted next basket (requires 3+ saved baskets)
- `GET /api/predictions/insights` — per-product frequency insights

### Prices
- `GET /api/prices/compare?basket_id=...` — basket total per chain (auth required)
- `GET /api/prices/product/:id` — per-chain prices for one product (no auth)

## Development

```bash
# Backend only
cd backend
pip install -r requirements.txt
python run.py

# Frontend only
cd frontend
npm install
npm run dev
```

## Reset Database

```bash
docker-compose down -v
docker-compose up
```

Seeds run automatically on first startup: ~269 products + 3-chain mock prices (807 price documents).
