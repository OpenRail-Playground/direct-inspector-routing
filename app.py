import json
import os
from datetime import date
from flask import Flask, jsonify, request
from routing_genious import main as compute_route

app = Flask(__name__, static_folder='.', static_url_path='')
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# ---- Load station list once at startup ----
with open('austrian_stations.json', 'r', encoding='utf-8') as f:
    station_entries = json.load(f)

stations = [
    entry['name'] if isinstance(entry, dict) else str(entry)
    for entry in station_entries
]
stations = sorted(stations)

stations_json = json.dumps(stations, ensure_ascii=False)

# Read HTML and inject real station list
with open('trip_planner_full_day.html', 'r', encoding='utf-8') as f:
    _raw_html = f.read()

_html = _raw_html.replace(
    'const SERVER_STATIONS = null; // populated by Flask',
    f'const SERVER_STATIONS = {stations_json}; // populated by Flask',
)


@app.route('/')
def index():
    return _html


@app.route('/api/search', methods=['POST'])
def search():
    data = request.get_json(force=True)
    submitted_date = data.get('date') or date.today().isoformat()

    def _normalize_time(time_str, fallback):
        value = (time_str or fallback).strip()
        if len(value) == 5:
            return value + ':00'
        return value

    submitted = {
        'from': data.get('from', ''),
        'to': data.get('to', ''),
        'date': submitted_date,
        'start_time': _normalize_time(data.get('start_time', ''), '08:00:00'),
        'end_time': _normalize_time(data.get('end_time', ''), '16:00:00'),
    }
    app.logger.info('Search submitted: %s', submitted)

    try:
        export_df = compute_route(
            day=submitted['date'],
            start_time=submitted['start_time'],
            end_time=submitted['end_time'],
            start_station=submitted['from'],
            end_station=submitted['to'],
            operational_trainnumber_weights_path=os.path.join(BASE_DIR, 'Input_data/operational_trainnumber_weights.csv'),
            calendar_dates_path=os.path.join(BASE_DIR, 'Input_data/calendar_dates.txt'),
            calendar_path=os.path.join(BASE_DIR, 'Input_data/calendar.txt'),
            stop_times_path=os.path.join(BASE_DIR, 'Input_data/stop_times.txt'),
            stops_path=os.path.join(BASE_DIR, 'Input_data/stops.txt'),
            trips_path=os.path.join(BASE_DIR, 'Input_data/trips.txt'),
        )
        app.logger.info('Route rows generated: %s', len(export_df))

        preview = export_df[['trip_short_name', 'stop_name', 'arrival_time', 'departure_time', 'weight']].copy()
        preview['arrival_time'] = preview['arrival_time'].astype(str)
        preview['departure_time'] = preview['departure_time'].astype(str)
        return jsonify({
            'status': 'ok',
            'submitted': submitted,
            'route_row_count': int(len(export_df)),
            'route_preview': preview.to_dict(orient='records'),
        })
    except Exception as exc:
        app.logger.exception('Route calculation failed')
        return jsonify({
            'status': 'error',
            'submitted': submitted,
            'message': str(exc),
        }), 500


if __name__ == '__main__':
    app.run(debug=True, port=5050)
