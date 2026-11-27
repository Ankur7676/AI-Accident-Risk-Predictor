from flask import Flask, request, jsonify
from utils.geocode import geocode_address
from utils.routing import fetch_routes
from utils.spatial import AccidentKDTree
import os
from utils.geocode import geocode_address
import pandas as pd

app = Flask(__name__)

# Load sample historical accidents for in-memory KDTree
acc_df = pd.read_csv('sample_data/historical_accidents_sample.csv')
# ...existing code...
points = [(r['Start_Lat'], r['Start_Lng'], r['Accident_Severity']) for _, r in acc_df.iterrows()]
# ...existing

@app.route('/geocode')
def geocode():
    address = request.args.get('address')
    if not address:
        return jsonify({'error': 'address required'}), 400
    res = geocode_address(address)
    if not res:
        return jsonify({'error': 'not found'}), 404
    lat, lng = res
    return jsonify({'lat': lat, 'lng': lng})

@app.route('/routes')
def routes():
    src = request.args.get('src')
    dst = request.args.get('dst')
    if not os.getenv('OPENROUTE_KEY'):
        return jsonify({'error': 'OPENROUTE_KEY not set'}), 500
    s_lat, s_lng = map(float, src.split(','))
    d_lat, d_lng = map(float, dst.split(','))
    routes = fetch_routes(s_lat, s_lng, d_lat, d_lng)
    return jsonify(routes)

@app.route('/risk', methods=['POST'])
def risk():
    # expects route polyline: list of [lat,lng]
    route = request.json.get('route')
    if not route:
        return jsonify({'error': 'route JSON body required'}), 400
    score = kdt.risk_for_line(route)
    return jsonify({'risk_score': score})

if __name__ == '__main__':
    app.run(debug=True, port = 5000)