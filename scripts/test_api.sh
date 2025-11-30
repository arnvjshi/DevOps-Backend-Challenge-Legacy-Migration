#!/usr/bin/env bash
# Simple test script to call the API endpoints
set -euo pipefail

BASE=${1:-http://127.0.0.1:8000}

echo "GET /api/products"
curl -sS "$BASE/api/products" | jq .

echo
echo "POST /api/order (product_id=101, quantity=2)"
curl -sS -X POST "$BASE/api/order" -H 'Content-Type: application/json' -d '{"product_id":101,"quantity":2}' | jq .
