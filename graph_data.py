"""
graph_data.py
=============
Builds the FULL Singapore MRT (heavy rail) network as a NetworkX graph.

- Nodes  = MRT stations (with real-world approximate latitude/longitude).
- Edges  = direct MRT connections between two physically adjacent stations.
- Weight = travel time between two adjacent stations, in minutes.

Coverage: North South Line (NSL), East West Line (EWL, incl. the Changi
Airport branch and Tuas West Extension), North East Line (NEL, incl.
Punggol Coast), Circle Line (CCL, incl. the Circle Line Extension and CCL6
which closes the loop through HarbourFront), Downtown Line (DTL) and the
Thomson-East Coast Line (TEL). LRT lines and lines still under construction
(Jurong Region Line, Cross Island Line) are not included.

Interchange stations (e.g. Dhoby Ghaut, City Hall, Outram Park, Marina Bay)
are stored as a SINGLE node even though they sit on multiple lines, because
physically they are one station you can walk between platforms of.
"""

import math
import networkx as nx

# ---------------------------------------------------------------------------
# 1. Station coordinates (approximate real-world latitude, longitude).
#    These are used for:
#       a) drawing the graph in its real geographic layout, and
#       b) computing the straight-line-distance heuristic used by
#          Greedy Best-First Search and A* Search.
# ---------------------------------------------------------------------------
STATION_COORDS = {
    # --- North South Line (NSL) ---
    "Jurong East": (1.3329, 103.7422),
    "Bukit Batok": (1.3490, 103.7495),
    "Bukit Gombak": (1.3588, 103.7517),
    "Choa Chu Kang": (1.3854, 103.7443),
    "Yew Tee": (1.3971, 103.7474),
    "Kranji": (1.4252, 103.7620),
    "Marsiling": (1.4327, 103.7742),
    "Woodlands": (1.4370, 103.7860),
    "Admiralty": (1.4406, 103.8009),
    "Sembawang": (1.4491, 103.8200),
    "Yishun": (1.4295, 103.8350),
    "Khatib": (1.4173, 103.8329),
    "Yio Chu Kang": (1.3817, 103.8449),
    "Ang Mo Kio": (1.3700, 103.8495),
    "Bishan": (1.3510, 103.8486),
    "Braddell": (1.3404, 103.8467),
    "Toa Payoh": (1.3327, 103.8474),
    "Novena": (1.3204, 103.8438),
    "Newton": (1.3127, 103.8383),
    "Orchard": (1.3040, 103.8318),
    "Somerset": (1.3006, 103.8384),
    "Dhoby Ghaut": (1.2988, 103.8455),
    "City Hall": (1.2931, 103.8520),
    "Raffles Place": (1.2841, 103.8514),
    "Marina Bay": (1.2762, 103.8544),
    "Marina South Pier": (1.2711, 103.8632),

    # --- East West Line (EWL), incl. Tuas West Extension + Changi Airport branch ---
    "Pasir Ris": (1.3729, 103.9493),
    "Tampines": (1.3546, 103.9438),
    "Simei": (1.3433, 103.9530),
    "Tanah Merah": (1.3274, 103.9463),
    "Bedok": (1.3240, 103.9300),
    "Kembangan": (1.3208, 103.9128),
    "Eunos": (1.3197, 103.9030),
    "Paya Lebar": (1.3177, 103.8925),
    "Aljunied": (1.3164, 103.8828),
    "Kallang": (1.3114, 103.8714),
    "Lavender": (1.3072, 103.8628),
    "Bugis": (1.3006, 103.8559),
    "Tanjong Pagar": (1.2765, 103.8460),
    "Outram Park": (1.2802, 103.8397),
    "Tiong Bahru": (1.2861, 103.8267),
    "Redhill": (1.2896, 103.8168),
    "Queenstown": (1.2946, 103.8060),
    "Commonwealth": (1.3023, 103.7982),
    "Buona Vista": (1.3070, 103.7904),
    "Dover": (1.3111, 103.7784),
    "Clementi": (1.3151, 103.7649),
    "Chinese Garden": (1.3423, 103.7326),
    "Lakeside": (1.3444, 103.7208),
    "Boon Lay": (1.3388, 103.7061),
    "Pioneer": (1.3376, 103.6975),
    "Joo Koon": (1.3277, 103.6784),
    "Gul Circle": (1.3196, 103.6607),
    "Tuas Crescent": (1.3208, 103.6491),
    "Tuas West Road": (1.3300, 103.6396),
    "Tuas Link": (1.3404, 103.6367),
    "Expo": (1.3350, 103.9615),
    "Changi Airport": (1.3572, 103.9879),

    # --- North East Line (NEL), incl. Punggol Coast extension ---
    "HarbourFront": (1.2653, 103.8200),
    "Chinatown": (1.2846, 103.8440),
    "Clarke Quay": (1.2884, 103.8465),
    "Little India": (1.3067, 103.8493),
    "Farrer Park": (1.3123, 103.8541),
    "Boon Keng": (1.3195, 103.8618),
    "Potong Pasir": (1.3313, 103.8687),
    "Woodleigh": (1.3390, 103.8707),
    "Serangoon": (1.3496, 103.8733),
    "Kovan": (1.3603, 103.8850),
    "Hougang": (1.3712, 103.8925),
    "Buangkok": (1.3829, 103.8930),
    "Sengkang": (1.3915, 103.8951),
    "Punggol": (1.4054, 103.9022),
    "Punggol Coast": (1.4127, 103.9088),

    # --- Circle Line (CCL), incl. CCLe (Bayfront/Marina Bay) + CCL6 (Keppel/Cantonment/Prince Edward Road) ---
    "Bras Basah": (1.2971, 103.8503),
    "Esplanade": (1.2934, 103.8556),
    "Promenade": (1.2932, 103.8610),
    "Nicoll Highway": (1.2996, 103.8635),
    "Stadium": (1.3028, 103.8749),
    "Mountbatten": (1.3061, 103.8823),
    "Dakota": (1.3084, 103.8887),
    "MacPherson": (1.3266, 103.8898),
    "Tai Seng": (1.3355, 103.8880),
    "Bartley": (1.3428, 103.8797),
    "Lorong Chuan": (1.3517, 103.8646),
    "Marymount": (1.3492, 103.8393),
    "Caldecott": (1.3378, 103.8395),
    "Botanic Gardens": (1.3226, 103.8156),
    "Farrer Road": (1.3175, 103.8073),
    "Holland Village": (1.3117, 103.7963),
    "one-north": (1.2995, 103.7873),
    "Kent Ridge": (1.2934, 103.7845),
    "Haw Par Villa": (1.2825, 103.7822),
    "Pasir Panjang": (1.2761, 103.7912),
    "Labrador Park": (1.2717, 103.8025),
    "Telok Blangah": (1.2705, 103.8093),
    "Keppel": (1.2707, 103.8203),
    "Cantonment": (1.2757, 103.8382),
    "Prince Edward Road": (1.2733, 103.8434),
    "Bayfront": (1.2820, 103.8590),

    # --- Downtown Line (DTL), incl. Hume infill station ---
    "Bukit Panjang": (1.3786, 103.7622),
    "Cashew": (1.3694, 103.7645),
    "Hillview": (1.3625, 103.7674),
    "Hume": (1.3505, 103.7686),
    "Beauty World": (1.3410, 103.7757),
    "King Albert Park": (1.3357, 103.7833),
    "Sixth Avenue": (1.3307, 103.7967),
    "Tan Kah Kee": (1.3260, 103.8073),
    "Stevens": (1.3200, 103.8258),
    "Rochor": (1.3038, 103.8528),
    "Downtown": (1.2794, 103.8528),
    "Telok Ayer": (1.2822, 103.8483),
    "Fort Canning": (1.2916, 103.8447),
    "Bencoolen": (1.2984, 103.8503),
    "Jalan Besar": (1.3054, 103.8556),
    "Bendemeer": (1.3134, 103.8620),
    "Geylang Bahru": (1.3211, 103.8712),
    "Mattar": (1.3266, 103.8830),
    "Ubi": (1.3298, 103.8994),
    "Kaki Bukit": (1.3350, 103.9090),
    "Bedok North": (1.3346, 103.9184),
    "Bedok Reservoir": (1.3363, 103.9330),
    "Tampines West": (1.3455, 103.9385),
    "Tampines East": (1.3559, 103.9552),
    "Upper Changi": (1.3417, 103.9614),

    # --- Thomson-East Coast Line (TEL) ---
    "Woodlands North": (1.4484, 103.7857),
    "Woodlands South": (1.4272, 103.7935),
    "Springleaf": (1.3968, 103.8182),
    "Lentor": (1.3846, 103.8360),
    "Mayflower": (1.3684, 103.8375),
    "Bright Hill": (1.3617, 103.8332),
    "Upper Thomson": (1.3546, 103.8330),
    "Napier": (1.3070, 103.8189),
    "Orchard Boulevard": (1.3037, 103.8258),
    "Great World": (1.2938, 103.8323),
    "Havelock": (1.2884, 103.8339),
    "Maxwell": (1.2802, 103.8443),
    "Shenton Way": (1.2775, 103.8508),
    "Gardens by the Bay": (1.2810, 103.8644),
    "Tanjong Rhu": (1.2946, 103.8746),
    "Katong Park": (1.2987, 103.8843),
    "Tanjong Katong": (1.3010, 103.8952),
    "Marine Parade": (1.3025, 103.9058),
    "Marine Terrace": (1.3070, 103.9143),
    "Siglap": (1.3140, 103.9280),
    "Bayshore": (1.3195, 103.9385),
    "Bedok South": (1.3221, 103.9450),
    "Sungei Bedok": (1.3227, 103.9550),
}

# ---------------------------------------------------------------------------
# 2. Direct MRT connections between physically adjacent stations, with the
#    travel time (in minutes) it takes a train to go from one station to
#    the next. These numbers approximate real SMRT/SBS Transit scheduled
#    running times. Where two lines share the same physical segment between
#    two interchange stations (e.g. City Hall <-> Raffles Place is used by
#    both NSL and EWL), the edge is only listed once.
# ---------------------------------------------------------------------------
STATION_EDGES = [
    # --- North South Line ---
    ("Jurong East", "Bukit Batok", 3),
    ("Bukit Batok", "Bukit Gombak", 2),
    ("Bukit Gombak", "Choa Chu Kang", 3),
    ("Choa Chu Kang", "Yew Tee", 2),
    ("Yew Tee", "Kranji", 4),
    ("Kranji", "Marsiling", 2),
    ("Marsiling", "Woodlands", 2),
    ("Woodlands", "Admiralty", 3),
    ("Admiralty", "Sembawang", 3),
    ("Sembawang", "Yishun", 3),
    ("Yishun", "Khatib", 2),
    ("Khatib", "Yio Chu Kang", 4),
    ("Yio Chu Kang", "Ang Mo Kio", 3),
    ("Ang Mo Kio", "Bishan", 3),
    ("Bishan", "Braddell", 2),
    ("Braddell", "Toa Payoh", 2),
    ("Toa Payoh", "Novena", 3),
    ("Novena", "Newton", 2),
    ("Newton", "Orchard", 3),
    ("Orchard", "Somerset", 2),
    ("Somerset", "Dhoby Ghaut", 2),
    ("Dhoby Ghaut", "City Hall", 2),
    ("City Hall", "Raffles Place", 2),   # shared segment: also EWL EW13-EW14
    ("Raffles Place", "Marina Bay", 3),
    ("Marina Bay", "Marina South Pier", 3),

    # --- East West Line (main trunk) ---
    ("Pasir Ris", "Tampines", 3),
    ("Tampines", "Simei", 3),
    ("Simei", "Tanah Merah", 3),
    ("Tanah Merah", "Bedok", 3),
    ("Bedok", "Kembangan", 2),
    ("Kembangan", "Eunos", 2),
    ("Eunos", "Paya Lebar", 2),
    ("Paya Lebar", "Aljunied", 2),
    ("Aljunied", "Kallang", 2),
    ("Kallang", "Lavender", 2),
    ("Lavender", "Bugis", 2),
    ("Bugis", "City Hall", 2),
    # City Hall - Raffles Place already listed under NSL
    ("Raffles Place", "Tanjong Pagar", 2),
    ("Tanjong Pagar", "Outram Park", 2),
    ("Outram Park", "Tiong Bahru", 2),
    ("Tiong Bahru", "Redhill", 2),
    ("Redhill", "Queenstown", 2),
    ("Queenstown", "Commonwealth", 2),
    ("Commonwealth", "Buona Vista", 2),
    ("Buona Vista", "Dover", 2),
    ("Dover", "Clementi", 2),
    ("Clementi", "Jurong East", 3),
    ("Jurong East", "Chinese Garden", 3),
    ("Chinese Garden", "Lakeside", 2),
    ("Lakeside", "Boon Lay", 3),
    ("Boon Lay", "Pioneer", 2),
    ("Pioneer", "Joo Koon", 3),
    ("Joo Koon", "Gul Circle", 3),
    ("Gul Circle", "Tuas Crescent", 2),
    ("Tuas Crescent", "Tuas West Road", 2),
    ("Tuas West Road", "Tuas Link", 2),

    # --- East West Line, Changi Airport branch ---
    ("Tanah Merah", "Expo", 3),
    ("Expo", "Changi Airport", 6),

    # --- North East Line ---
    ("HarbourFront", "Outram Park", 4),
    ("Outram Park", "Chinatown", 2),
    ("Chinatown", "Clarke Quay", 2),
    ("Clarke Quay", "Dhoby Ghaut", 2),
    ("Dhoby Ghaut", "Little India", 2),
    ("Little India", "Farrer Park", 2),
    ("Farrer Park", "Boon Keng", 2),
    ("Boon Keng", "Potong Pasir", 2),
    ("Potong Pasir", "Woodleigh", 2),
    ("Woodleigh", "Serangoon", 2),
    ("Serangoon", "Kovan", 2),
    ("Kovan", "Hougang", 2),
    ("Hougang", "Buangkok", 2),
    ("Buangkok", "Sengkang", 2),
    ("Sengkang", "Punggol", 3),
    ("Punggol", "Punggol Coast", 3),

    # --- Circle Line (main loop, Dhoby Ghaut -> HarbourFront) ---
    ("Dhoby Ghaut", "Bras Basah", 2),
    ("Bras Basah", "Esplanade", 2),
    ("Esplanade", "Promenade", 1),
    ("Promenade", "Nicoll Highway", 2),
    ("Nicoll Highway", "Stadium", 2),
    ("Stadium", "Mountbatten", 2),
    ("Mountbatten", "Dakota", 2),
    ("Dakota", "Paya Lebar", 2),
    ("Paya Lebar", "MacPherson", 3),
    ("MacPherson", "Tai Seng", 2),
    ("Tai Seng", "Bartley", 3),
    ("Bartley", "Serangoon", 3),
    ("Serangoon", "Lorong Chuan", 2),
    ("Lorong Chuan", "Bishan", 3),
    ("Bishan", "Marymount", 3),
    ("Marymount", "Caldecott", 2),
    ("Caldecott", "Botanic Gardens", 4),
    ("Botanic Gardens", "Farrer Road", 2),
    ("Farrer Road", "Holland Village", 2),
    ("Holland Village", "Buona Vista", 2),
    ("Buona Vista", "one-north", 2),
    ("one-north", "Kent Ridge", 2),
    ("Kent Ridge", "Haw Par Villa", 2),
    ("Haw Par Villa", "Pasir Panjang", 2),
    ("Pasir Panjang", "Labrador Park", 3),
    ("Labrador Park", "Telok Blangah", 2),
    ("Telok Blangah", "HarbourFront", 2),

    # --- Circle Line Stage 6, closing the loop: HarbourFront -> ... -> Marina Bay -> Bayfront -> Promenade ---
    ("HarbourFront", "Keppel", 2),
    ("Keppel", "Cantonment", 2),
    ("Cantonment", "Prince Edward Road", 2),
    ("Prince Edward Road", "Marina Bay", 2),
    ("Marina Bay", "Bayfront", 2),
    ("Bayfront", "Promenade", 2),   # shared segment: also DTL DT15-DT16

    # --- Downtown Line ---
    ("Bukit Panjang", "Cashew", 2),
    ("Cashew", "Hillview", 2),
    ("Hillview", "Hume", 2),
    ("Hume", "Beauty World", 2),
    ("Beauty World", "King Albert Park", 2),
    ("King Albert Park", "Sixth Avenue", 2),
    ("Sixth Avenue", "Tan Kah Kee", 2),
    ("Tan Kah Kee", "Botanic Gardens", 2),
    ("Botanic Gardens", "Stevens", 3),
    ("Stevens", "Newton", 2),
    ("Newton", "Little India", 3),
    ("Little India", "Rochor", 2),
    ("Rochor", "Bugis", 2),
    ("Bugis", "Promenade", 2),
    # Promenade - Bayfront already listed under Circle Line
    ("Bayfront", "Downtown", 2),
    ("Downtown", "Telok Ayer", 2),
    ("Telok Ayer", "Chinatown", 2),
    ("Chinatown", "Fort Canning", 2),
    ("Fort Canning", "Bencoolen", 2),
    ("Bencoolen", "Jalan Besar", 2),
    ("Jalan Besar", "Bendemeer", 2),
    ("Bendemeer", "Geylang Bahru", 2),
    ("Geylang Bahru", "Mattar", 2),
    ("Mattar", "MacPherson", 2),
    ("MacPherson", "Ubi", 3),
    ("Ubi", "Kaki Bukit", 2),
    ("Kaki Bukit", "Bedok North", 2),
    ("Bedok North", "Bedok Reservoir", 3),
    ("Bedok Reservoir", "Tampines West", 3),
    ("Tampines West", "Tampines", 2),
    ("Tampines", "Tampines East", 2),
    ("Tampines East", "Upper Changi", 3),
    ("Upper Changi", "Expo", 3),

    # --- Thomson-East Coast Line ---
    ("Woodlands North", "Woodlands", 2),
    ("Woodlands", "Woodlands South", 2),
    ("Woodlands South", "Springleaf", 4),
    ("Springleaf", "Lentor", 3),
    ("Lentor", "Mayflower", 2),
    ("Mayflower", "Bright Hill", 2),
    ("Bright Hill", "Upper Thomson", 2),
    ("Upper Thomson", "Caldecott", 3),
    ("Caldecott", "Stevens", 4),
    ("Stevens", "Napier", 3),
    ("Napier", "Orchard Boulevard", 2),
    ("Orchard Boulevard", "Orchard", 2),
    ("Orchard", "Great World", 3),
    ("Great World", "Havelock", 2),
    ("Havelock", "Outram Park", 3),
    ("Outram Park", "Maxwell", 2),
    ("Maxwell", "Shenton Way", 2),
    ("Shenton Way", "Marina Bay", 2),
    ("Marina Bay", "Gardens by the Bay", 3),
    ("Gardens by the Bay", "Tanjong Rhu", 3),
    ("Tanjong Rhu", "Katong Park", 3),
    ("Katong Park", "Tanjong Katong", 2),
    ("Tanjong Katong", "Marine Parade", 2),
    ("Marine Parade", "Marine Terrace", 2),
    ("Marine Terrace", "Siglap", 2),
    ("Siglap", "Bayshore", 3),
    ("Bayshore", "Bedok South", 2),
    ("Bedok South", "Sungei Bedok", 3),
]


def build_mrt_graph():
    """
    Builds and returns the full Singapore MRT network as an undirected,
    weighted NetworkX graph.

    Each node stores its (lat, lon) position under the "pos" attribute
    (as (lon, lat) so it can be passed straight into matplotlib as an
    (x, y) coordinate). Each edge stores its travel time under the
    "weight" attribute.
    """
    G = nx.Graph()

    for station, (lat, lon) in STATION_COORDS.items():
        # pos is stored as (lon, lat) = (x, y) for plotting on a normal map
        G.add_node(station, lat=lat, lon=lon, pos=(lon, lat))

    for station_a, station_b, travel_time in STATION_EDGES:
        G.add_edge(station_a, station_b, weight=travel_time)

    return G


def haversine_km(coord1, coord2):
    """
    Computes the great-circle (straight-line) distance between two
    (lat, lon) points on Earth, in kilometres, using the Haversine formula.
    """
    lat1, lon1 = coord1
    lat2, lon2 = coord2
    R = 6371.0  # Earth's radius in km

    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    d_phi = math.radians(lat2 - lat1)
    d_lambda = math.radians(lon2 - lon1)

    a = (math.sin(d_phi / 2) ** 2
         + math.cos(phi1) * math.cos(phi2) * math.sin(d_lambda / 2) ** 2)
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


def heuristic_time(G, node, goal):
    """
    Heuristic function h(n) used by Greedy Best-First Search and A* Search.

    It estimates the travel time (in minutes) from `node` to `goal` as the
    straight-line ("as the crow flies") distance between them, assuming a
    generous average train speed of 60 km/h (1 km per minute).

    Because 60 km/h is faster than the MRT's real average speed (~40 km/h
    including station stops), this heuristic never over-estimates the true
    remaining travel time along the tracks. That makes it "admissible",
    which is required for A* Search to guarantee the optimal (lowest-cost)
    path.
    """
    coord_node = (G.nodes[node]["lat"], G.nodes[node]["lon"])
    coord_goal = (G.nodes[goal]["lat"], G.nodes[goal]["lon"])
    distance_km = haversine_km(coord_node, coord_goal)
    speed_km_per_min = 1.0  # 60 km/h == 1 km/min
    return distance_km / speed_km_per_min
