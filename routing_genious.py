#!/usr/bin/env python
# coding: utf-8

import pandas as pd
import numpy as np
import networkx as nx

#day = '2026-07-01'
#start_time = '8:00:00'
#end_time = '16:00:00'
#start_station = "Wien Hauptbahnhof"
#end_station = "Wien Hauptbahnhof"

def main(day, start_time, end_time, start_station, end_station, 
         operator_weights_path = "Input_data/operational_trainnumber_weights.csv", 
         calendar_dates_path = "Input_data/calendar_dates.txt", 
         calendar_path = "Input_data/calendar.txt", 
         stop_times_path = "Input_data/stop_times.txt", 
         stops_path = "Input_data/stops.txt", 
         trip_path = "Input_data/trips.txt"):
    

    calendar_day = pd.Timestamp(day)
    weekday = calendar_day.day_name().lower() 
    start_time = pd.Timedelta(start_time)
    end_time = pd.Timedelta(end_time)


    df_calendar_dates= pd.read_csv(calendar_dates_path)

    df_weights = pd.read_csv(operator_weights_path)

    df_weights = df_weights[['trainNumber','rating']]

    df_calendar_dates['date'] = pd.to_datetime(df_calendar_dates['date'], format='%Y%m%d')

    df_calendar_dates = df_calendar_dates[df_calendar_dates['exception_type'] == 2]
    df_calendar_dates = df_calendar_dates[df_calendar_dates['date'] == calendar_day]
    df_calendar_dates

    df_calendar= pd.read_csv(calendar_path)

    df_calendar

    df_calendar_filtered = df_calendar[~df_calendar['service_id'].isin(df_calendar_dates['service_id'])]

    df_calendar_filtered = df_calendar_filtered[df_calendar_filtered[weekday] == 1]

    df_calendar_filtered

    df_trip = pd.read_csv(trip_path)

    df = df_calendar_filtered.merge(df_trip, on='service_id', how='inner')

    df['trip_short_name'].is_unique

    df_stored = df.sort_values('trip_short_name')
    df_stored

    df_stored_duplicates = df_stored[df_stored['trip_short_name'].duplicated(keep=False)]
    #df_stored_duplicates.to_excel("RJ is there.xlsx")

    df_stored = df_stored[~df_stored['trip_short_name'].duplicated(keep=False)]

    df_stored

    df_stored = df_stored[df_stored['trip_short_name'].notnull()]

    df_stored = df_stored[['trip_id', 'trip_short_name']]
    df_stored

    #print(df_stored['trip_id'].is_unique)
    #print(df_stored['trip_short_name'].is_unique)

    df_stored['trainNumber'] = df_stored['trip_short_name'].str.extract(r'(\d+)')

    df_stored['trainNumber'] = df_stored['trainNumber'].astype(int)

    df_stored = df_stored.merge(df_weights, on='trainNumber', how='left')
    df_stored['rating'] = df_stored['rating'].fillna(0)
    df_stored


    df_trip = df_stored.copy()

    #df_trip.info()

    df_stop = pd.read_csv(stop_times_path)

    df_stop

    df_stop['arrival_time'] = pd.to_timedelta(df_stop['arrival_time'])
    df_stop['departure_time'] = pd.to_timedelta(df_stop['departure_time'])

    df_stop = df_stop[
        (df_stop['arrival_time'] < pd.Timedelta('24h')) &
        (df_stop['departure_time'] < pd.Timedelta('24h'))
    ]

    #df_stop.info()

    df_stop = df_stop[['trip_id', 'arrival_time', 'departure_time', 'stop_id', 'stop_sequence']]

    df_stop = df_stop[
        (df_stop['arrival_time'] >= start_time) &
        (df_stop['departure_time'] <= end_time)
    ]

    df_stop

    #df_trip.info()

    df_trip

    # df_trip = df_trip[['service_id', 'trip_id', 'trip_short_name']]

    df_trip['trip_id'].is_unique

    df_trip

    # df = df_trip.merge(df_stop, on='trip_id', how='left')
    df = df_trip.merge(df_stop, on='trip_id', how='inner')

    df

    df_stops= pd.read_csv(stops_path)

    df_stops


    df_stops = df_stops[['stop_id', 'stop_name']]
    df_stops

    df = df.merge(df_stops, on='stop_id', how='left')

    df = df.sort_values(['trip_id', 'stop_sequence'])

    #df.to_csv("df.csv", index=False)

    start_row = {'trip_short_name': 'inspector_arrival_1', 'arrival_time': start_time, 'departure_time': start_time, 'stop_id': 'inspector_arrival_1', 'stop_sequence': 0, 'stop_name': start_station}
    end_row = {'trip_short_name': 'inspector_departure_1', 'arrival_time': end_time, 'departure_time': end_time, 'stop_id': 'inspector_arrival_1', 'stop_sequence': 0, 'stop_name': end_station}
    df = pd.concat([df, pd.DataFrame([start_row])], ignore_index=True)
    df = pd.concat([df, pd.DataFrame([end_row])], ignore_index=True)

    df['vertex_id'] = df['stop_name'].astype(str) + df['trip_short_name'].astype(str)


    #pd.set_option('display.max_rows', None)
    #df['stop_name'].value_counts()

    G = nx.DiGraph()

    G.add_nodes_from(df['vertex_id'])

    for id in df['trip_id'].unique():
        trip_df = df[df['trip_id'] == id]
        for i in range(len(trip_df) - 1):
            source = trip_df.iloc[i]['vertex_id']
            target = trip_df.iloc[i + 1]['vertex_id']
            G.add_edge(source, target)

    departure_lookup = df.set_index('vertex_id')['departure_time']
    arrival_lookup = df.set_index('vertex_id')['arrival_time']
    rating_lookup = df.set_index('vertex_id')['rating']

    weights = {
        (s, t): (arrival_lookup[t] - departure_lookup[s]) / pd.Timedelta(hours=1) * rating_lookup[s]
        for s, t in G.edges()
    }
    nx.set_edge_attributes(G, weights, 'weight')

    df_merged = df.merge(df, on='stop_name', suffixes=('_from', '_to'))
    df_merged = df_merged[
        (df_merged['vertex_id_from'] != df_merged['vertex_id_to']) &
        (df_merged['departure_time_to'] > df_merged['arrival_time_from'] + pd.Timedelta(minutes=10)) #&
        #(df_merged['departure_time_to'] < df_merged['arrival_time_from'] + pd.Timedelta(minutes=60))
    ]
    G.add_edges_from([
        (u, v, {'weight': 0}) 
        for u, v in zip(df_merged['vertex_id_from'], df_merged['vertex_id_to'])
    ])

    cycles = list(nx.simple_cycles(G))
    #print(len(cycles))
    for cycle in cycles:
        #print(f"Cycle detected: {cycle}")
        #print(len(cycles))
        G.remove_edges_from([(cycle[i], cycle[(i + 1) % len(cycle)]) for i in range(len(cycle))])

    cycles = list(nx.simple_cycles(G))
    #print(len(cycles))

    df[df['vertex_id'].isin([v for cycle in cycles[:1] for v in cycle])]

    G1 = G.copy()
    #path = nx.dag_longest_path(G1, weight='weight')

    for u, v, d in G.edges(data=True):
        d['neg_weight'] = -d['weight']

    path = nx.bellman_ford_path(G, source= start_station + 'inspector_arrival_1', target=end_station + 'inspector_departure_1', weight='neg_weight')
    len(path)

    export_df =df[df['vertex_id'].isin(path)].sort_values(['arrival_time']).copy()

    export_df = export_df.drop(columns=['trip_id', 'stop_id', 'stop_sequence', 'vertex_id', "trainNumber"])
    export_df = export_df.iloc[1:-1]  # Exclude the first and last rows (inspector arrival and departure)
    export_df = export_df.rename(columns={'rating': 'weight'})

    #export_df.to_pickle("export_df.pkl")

    return export_df
