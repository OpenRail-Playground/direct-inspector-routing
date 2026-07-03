# DIRECT-Planner

An internal route-planning tool for train quality-check inspectors. Inspectors need to cover specific trains during their shifts — this app takes a start station, end station and a time window, then computes the optimal sequence of trains to ride, weighted toward the ones that need higher priority inspection coverage.

Instead of a general-purpose passenger journey planner, this is built around the inspector's actual workflow: hop on a train, ride it, get off, transfer, repeat — covering as much relevant ground as possible within a shift — then return to the depot/home station by the end of the window.

## Background

<p align="center">
  <img alt="Hack4Rail Logo" src="img/hack4rail-logo.jpg" width="400"/>
</p>

This project has been initiated during the [Hack4Rail 2026](https://hack4rail.org/), a joint hackathon organised by the railway companies SBB, ÖBB, and DB in partnership with the OpenRail Association.

## Features

    Mobile app UI — an iPhone-shaped mock interface built with plain HTML/CSS/JS, designed to be used on a phone during a shift
    Login screen — simple demo auth flow (one login per inspector)
    Route search — From / To stations (depot/home station in both fields for a round-trip shift), time window, and date
    Real GTFS routing — backend builds a time-expanded graph from real schedule data (stop_times.txt, trips.txt, calendar.txt, etc.) and finds the best path using NetworkX
    Inspection priority weighting — routes are scored using operational_trainnumber_weights.csv, so the planner favors trains that are due or overdue for a quality check, rather than just the fastest connection
    List view — departure-board style itinerary with each leg's train number, times, and expandable intermediate stops, so the inspector knows exactly which train to board and what it stops at along the way
    Map view — the computed shift route is drawn over an outline of Austria, with each leg color-coded, for a quick visual sense of ground covered

## Project structure
.
├── app.py                      # Flask server — serves the frontend and exposes /api/search
├── routing_genious.py          # Core routing engine (GTFS parsing + graph search)
├── trip_planner_full_day.html  # Frontend markup
├── styles.css                  # Frontend styling
├── script.js                   # Frontend logic (search, rendering, map)
├── austrian_stations.json      # List of station names used to populate the From/To dropdowns
├── export_df.pkl               # Example precomputed route output (sample data)
└── Input_data/
    ├── stop_times.txt
    ├── stops.txt
    ├── trips.txt
    ├── calendar.txt
    ├── calendar_dates.txt
    └── operational_trainnumber_weights.csv

    Note: Input_data/ (the raw GTFS feed + weights file) is not included in this repo by default (we use _real data, not included, see .gitignore) — see Data setup below.

## Install
Prerequisites

    Python 3.9+
    pip

Install dependencies

1
pip install flask pandas numpy networkx

Run the app

1
python app.py

The server starts on http://localhost:5050. Open it in a browser (or resize your browser to mobile width for the best look).

## Data setup

The routing engine expects a standard GTFS feed plus one custom file, all placed in Input_data/:

| File | Description |
|---|---|
| stops.txt | Standard GTFS stops table |
| stop_times.txt | Standard GTFS stop times table |
| trips.txt | Standard GTFS trips table |
| calendar.txt | Standard GTFS service calendar |
| calendar_dates.txt | Standard GTFS calendar exceptions |
| operational_trainnumber_weights.csv | Custom file with columns trainNumber, rating — the inspection-priority score per train, used to bias the route toward trains that need a quality check |

You can source a GTFS feed for Austria from data.gv.at or the ÖBB open data portal, or substitute your own regional feed.

## How routing works

routing_genious.py (main()):

    Filters calendar.txt / calendar_dates.txt down to services running on the requested date
    Joins in trips.txt and de-duplicates trip short names, attaching a rating from operational_trainnumber_weights.csv — this rating is effectively an inspection-priority score per train number (e.g. trains overdue for a quality check get a higher rating, so the planner is more likely to route the inspector onto them)
    Filters stop_times.txt to the requested shift window
    Builds a directed graph (networkx.DiGraph) where each node is a (stop, trip) pair:
        Ride edges connect consecutive stops on the same trip
        Transfer edges connect different trips at the same station, if there's at least a 10-minute connection buffer (enough time for the inspector to physically change trains)
    Removes cycles to keep the graph a DAG-like structure for path search
    Adds synthetic inspector_arrival / inspector_departure anchor nodes at the requested start/end station and time — these represent the inspector clocking on and off shift at their depot
    Runs a Bellman-Ford search to find the path maximizing total weighted inspection coverage between the anchors — i.e. the shift that rides the highest-priority trains, not necessarily the fastest possible trip
    Returns a clean DataFrame of the resulting itinerary (export_df) — one row per stop, with arrival/departure times, train short name, and weight (inspection priority)

The Flask layer (app.py) wraps this in a /api/search POST endpoint and serves the frontend with the station list injected server-side.

## Frontend overview

The frontend is designed to be opened on an inspector's phone at the start of a shift to plan their inspection round.

    trip_planner_full_day.html — structure for the login screen and the main app screen (search form, result list, map)
    styles.css — all visual styling: the phone-frame mockup, departure-board result styling, map styling, login screen
    script.js — handles:
        Login flow (demo-only, no real auth)
        Populating From/To dropdowns from SERVER_STATIONS
        Calling /api/search and rendering the response
        Toggling intermediate stops per leg
        Drawing the computed route on an SVG map of Austria

## License

<!-- If you decide for another license, please change it here, and exchange the LICENSE file -->

The content of this repository is licensed under the [Apache 2.0 license](LICENSE).