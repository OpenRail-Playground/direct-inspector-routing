#!/usr/bin/env python
# coding: utf-8

import pandas as pd
import networkx as nx

MIN_TRANSFER_MINUTES = 10 # minimal tranfer time between different trains at one parent station
MAX_TRANSFER_MINUTES = 3*60 # maximal tranfer time between different trains at one parent station

#example data:
#day = '2026-07-01'
#start_time = '10:00:00'
#end_time = '18:00:00'
#start_station = "Villach Hauptbahnhof"
#end_station = "Villach Hauptbahnhof"
def main(day, start_time, end_time, start_station, end_station, 
         operational_trainnumber_weights_path = "Input_data/operational_trainnumber_weights.csv", 
         calendar_dates_path = "Input_data/calendar_dates.txt", 
         calendar_path = "Input_data/calendar.txt", 
         stop_times_path = "Input_data/stop_times.txt", 
         stops_path = "Input_data/stops.txt", 
         trips_path = "Input_data/trips.txt"):

    # Prepare the data
    calendar_day = pd.Timestamp(day)
    weekday = calendar_day.day_name().lower() 
    start_time = pd.Timedelta(start_time)
    end_time = pd.Timedelta(end_time)

    df_calendar_dates= pd.read_csv(calendar_dates_path)
    df_calendar_dates['date'] = pd.to_datetime(df_calendar_dates['date'], format='%Y%m%d')
    df_calendar_dates = df_calendar_dates[(df_calendar_dates['exception_type'] == 2) & (df_calendar_dates['date'] == calendar_day)]

    df_calendar= pd.read_csv(calendar_path)
    df_calendar_filtered = df_calendar[(~df_calendar['service_id'].isin(df_calendar_dates['service_id'])) & (df_calendar[weekday] == 1)]
    
    df_stored = pd.read_csv(trips_path)
    df = df_calendar_filtered.merge(df_stored, on='service_id', how='inner')
    df_stored = df.sort_values('trip_short_name')

    #df_stored_duplicates = df_stored[df_stored['trip_short_name'].duplicated(keep=False)]
    #df_stored_duplicates.to_excel("RJ is there.xlsx")

    df_stored = df_stored[~df_stored['trip_short_name'].duplicated(keep=False)]
    df_stored = df_stored[df_stored['trip_short_name'].notnull()]
    df_stored = df_stored[['trip_id', 'trip_short_name']]
    #print(df_stored['trip_id'].is_unique)
    #print(df_stored['trip_short_name'].is_unique)
    df_stored['trainNumber'] = df_stored['trip_short_name'].str.extract(r'(\d+)')
    df_stored['trainNumber'] = df_stored['trainNumber'].astype(int)

    df_weights = pd.read_csv(operational_trainnumber_weights_path)
    df_weights = df_weights[['trainNumber','rating']]
    df_weights = df_weights.rename(columns={'rating': 'weight'})
    df_stored = df_stored.merge(df_weights, on='trainNumber', how='left')
    df_stored['weight'] = df_stored['weight'].fillna(0)

    df_stop_times = pd.read_csv(stop_times_path)
    df_stop_times['arrival_time'] = pd.to_timedelta(df_stop_times['arrival_time'])
    df_stop_times['departure_time'] = pd.to_timedelta(df_stop_times['departure_time'])
    df_stop_times = df_stop_times[
        (df_stop_times['arrival_time'] < pd.Timedelta('24h')) &
        (df_stop_times['departure_time'] < pd.Timedelta('24h'))
    ]
    df_stop_times = df_stop_times[['trip_id', 'arrival_time', 'departure_time', 'stop_id', 'stop_sequence']]
    df_stop_times = df_stop_times[
        (df_stop_times['departure_time'] >= start_time) &
        (df_stop_times['arrival_time'] <= end_time)
    ]

    #df_stored = df_stored[['service_id', 'trip_id', 'trip_short_name']]
    #print(df_stored['trip_id'].is_unique)

    df = df_stored.merge(df_stop_times, on='trip_id', how='inner')

    df_stops= pd.read_csv(stops_path)
    df_stops = df_stops[['stop_id', 'stop_name',"parent_station"]]
    df_stops = df_stops.merge(df_stops, left_on='parent_station', right_on='stop_id', suffixes=('', '_parent'), how='left')
    df_stops["stop_name_parent"] = df_stops["stop_name_parent"].fillna(df_stops["stop_name"])
    df_stops = df_stops[['stop_id', 'stop_name',"parent_station","stop_name_parent"]]
    df = df.merge(df_stops, on='stop_id', how='left')

    start_row = {'trip_short_name': 'inspector_arrival_1', 'arrival_time': start_time - pd.Timedelta(minutes=MIN_TRANSFER_MINUTES), 'departure_time': start_time - pd.Timedelta(minutes=MIN_TRANSFER_MINUTES), 'stop_id': 'inspector_arrival_1', 'stop_sequence': 0, 'stop_name_parent': start_station}
    end_row = {'trip_short_name': 'inspector_departure_1', 'arrival_time': end_time, 'departure_time': end_time, 'stop_id': 'inspector_arrival_1', 'stop_sequence': 0, 'stop_name_parent': end_station}
    df = pd.concat([df, pd.DataFrame([start_row, end_row])], ignore_index=True)

    df['vertex_id'] = df['stop_name_parent'].astype(str) + df['trip_short_name'].astype(str)

    # Build directed graph G of transition possibilities
    G = nx.DiGraph()
    # inside the graph, we are working with times in minutes since midnight
    df['arrival_time_minutes'] = df['arrival_time'].dt.total_seconds() / 60
    df['departure_time_minutes'] = df['departure_time'].dt.total_seconds() / 60
    node_df = df
    node_df = node_df.drop(columns=['arrival_time', 'departure_time'])
    node_dict = node_df.set_index("vertex_id").to_dict(orient="index")
    G.add_nodes_from(node_dict.items())
    #G.add_nodes_from(df['vertex_id'])

    df = df.sort_values(['trip_id', 'stop_sequence'])
    #df.to_csv("df.csv", index=False)
    next_vertex = df.groupby('trip_id', dropna=True)['vertex_id'].shift(-1)
    has_next = next_vertex.notna()
    leg_weight = (df.groupby('trip_id', dropna=True)['arrival_time_minutes'].shift(-1) - df['departure_time_minutes']) * (1/60) * df['weight']
    G.add_weighted_edges_from(zip(df.loc[has_next, 'vertex_id'], next_vertex[has_next], leg_weight[has_next]), weight='weight')


    df_merged = df.merge(df, on='stop_name_parent', suffixes=('_from', '_to'))
    df_merged = df_merged[
        (df_merged['vertex_id_from'] != df_merged['vertex_id_to']) &
        (df_merged['departure_time_minutes_to'] >= df_merged['arrival_time_minutes_from'] + MIN_TRANSFER_MINUTES) &
        (df_merged['departure_time_minutes_to'] <= df_merged['arrival_time_minutes_from'] + MAX_TRANSFER_MINUTES)
    ]
    G.add_edges_from(zip(df_merged['vertex_id_from'], df_merged['vertex_id_to']))

    #directed cycle detection and removal; not necessary with bellman-ford
    #cycles = list(nx.simple_cycles(G))
    #print(len(cycles))
    #for cycle in cycles:
    #    #print(f"Cycle detected: {cycle}")
    #    #print(len(cycles))
    #    G.remove_edges_from([(cycle[i], cycle[(i + 1) % len(cycle)]) for i in range(len(cycle))])
    #cycles = list(nx.simple_cycles(G))
    #df[df['vertex_id'].isin([v for cycle in cycles[:1] for v in cycle])]

    #print(len(G.nodes()))
    #print(len(G.edges()))
    #nx.write_graphml(G, 'Graph_G.graphml', infer_numeric_types=True)

    # Find best path
    source = f"{start_station}inspector_arrival_1"
    target = f"{end_station}inspector_departure_1"
    path = nx.bellman_ford_path(G, source=source, target=target, weight=lambda u, v, d: -d.get('weight', 0.0))
    # Build export
    export_df = df[df['vertex_id'].isin(path)].sort_values(['departure_time']).copy()
    export_df = export_df.drop(columns=['trip_id', 'stop_id', 'stop_sequence', 'vertex_id', "trainNumber","parent_station"])
    export_df = export_df.iloc[1:-1]  # Exclude the first and last rows (inspector arrival and departure)

    return export_df
