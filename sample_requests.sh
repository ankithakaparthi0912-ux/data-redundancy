#!/usr/bin/env bash
curl -X POST http://127.0.0.1:5000/ingest -H "Content-Type: application/json" -d '{"name":"Alice Johnson","address":"123 Main St","phone":"+1 (555) 123-4567","email":"alice@example.com","source":"api"}'

curl -X POST http://127.0.0.1:5000/ingest -H "Content-Type: application/json" -d '{"name":"alice johnson","address":"123 main street","phone":"5551234567","email":"alice@example.com","source":"api"}'
