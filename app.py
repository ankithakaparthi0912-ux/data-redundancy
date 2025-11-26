from flask import Flask, request, jsonify
from db import init_db
from dedupe import decide_and_write
import os

app = Flask(__name__)

# ---- REMOVE before_first_request (removed in Flask 2.3.x)
# ---- Manually initialize DB at startup instead
def initialize():
    init_db()

@app.route('/ingest', methods=['POST'])
def ingest():
    payload = request.get_json()
    if not payload:
        return jsonify({'error': 'invalid json'}), 400

    required = ['name']
    for r in required:
        if r not in payload:
            return jsonify({'error': f'missing {r}'}), 400

    res = decide_and_write(payload)
    return jsonify(res)

@app.route('/')
def index():
    return 'Data Redundancy Removal Prototype Running'

if __name__ == '__main__':
    initialize()  # <-- initialize DB only
