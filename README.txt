================================================================================
  DATA VISUALIZATION PROJECT — README
  Track A: Social Network Visualization & Community Discovery
  Track B: Real-Time Data Visualization (Live Crypto Dashboard)
================================================================================

GROUP MEMBERS
--------------------------------------------------------------------------------
  1. Sevval Nisa Sungur
  2. Havin Su Birim
  3. Bilal Karadeniz
  4. Ahmet Satuk Bugra Demirel

--------------------------------------------------------------------------------
PROJECT STRUCTURE
--------------------------------------------------------------------------------

  /crypto_network/
  |
  |-- TRACK A: Social Network
  |   |-- step1_download.py        # Downloads Bitcoin OTC dataset from Stanford SNAP
  |   |-- step2_network.py         # Builds graph, runs Louvain community detection
  |   |-- step3_visualize.py       # Generates interactive PyVis HTML visualization
  |   |-- step4_export.py          # Exports node table, edge list, community summary
  |   |
  |   |-- bitcoin_network.html     # [OUTPUT] Interactive network visualization
  |   |-- final_edge_list.csv      # [OUTPUT] Edge list with tie strength
  |   |-- final_node_table.csv     # [OUTPUT] Node table with centrality metrics
  |   |-- community_summary.csv    # [OUTPUT] Community-level statistics
  |   |-- bitcoin_network.gexf     # [OUTPUT] Graph file (importable in Gephi)
  |
  |-- TRACK B: Real-Time Dashboard
  |   |-- track_b_dashboard.py     # Live crypto monitoring dashboard (Streamlit)
  |
  |-- REPORTS
  |   |-- track_a_technical_report.pdf   # Track A Technical Memo
  |   |-- track_b_technical_report.pdf   # Track B Technical Memo
  |
  |-- README.txt                   # This file

--------------------------------------------------------------------------------
HOW TO RUN — TRACK A (Social Network Visualization)
--------------------------------------------------------------------------------

REQUIREMENTS:
  Python 3.8+
  pip install -r requirements.txt

STEPS:
  1. Open terminal and navigate to the project folder:
        cd crypto_network

  2. Activate virtual environment (if applicable):
        venv\Scripts\activate        (Windows)
        source venv/bin/activate     (Mac/Linux)

  3. Run the scripts in order:
        python step1_download.py     # Downloads dataset (~5MB)
        python step2_network.py      # Builds graph & detects communities (~1-2 min)
        python step3_visualize.py    # Generates bitcoin_network.html
        python step4_export.py       # Exports CSV files

  4. Open the visualization:
        start bitcoin_network.html   (Windows)
        open bitcoin_network.html    (Mac)

  The interactive HTML file opens in your browser.
  - Drag nodes to explore the network
  - Hover over a node to see its community, degree, and centrality
  - Node SIZE = Degree Centrality (larger = more connected)
  - Node COLOR = Community (Louvain partition)

--------------------------------------------------------------------------------
HOW TO RUN — TRACK B (Live Crypto Dashboard)
--------------------------------------------------------------------------------

REQUIREMENTS:
  Python 3.8+
  pip install -r requirements.txt
  No API key required.

STEPS:
  1. Open terminal and navigate to the project folder:
        cd crypto_network

  2. Activate virtual environment (if applicable):
        venv\Scripts\activate        (Windows)
        source venv/bin/activate     (Mac/Linux)

  3. Run the dashboard:
        streamlit run track_b_dashboard.py

  4. The dashboard opens automatically at:
        http://localhost:8501

DASHBOARD FEATURES:
  - Live BTC, ETH, BNB prices updated every 60 seconds (configurable)
  - Rolling line chart showing last 30 data points (sliding window)
  - Visual alert (red card + pulsing border) when 24h change drops below -2%
  - Alert threshold adjustable via sidebar
  - Last Updated timestamp displayed at all times
  - Alert log persists across refresh cycles

NOTE: Internet connection required to fetch live data from CoinGecko API.

--------------------------------------------------------------------------------
DATASET INFORMATION (Track A)
--------------------------------------------------------------------------------

  Name    : Bitcoin OTC Trust Network
  Source  : Stanford Network Analysis Project (SNAP)
  URL     : https://snap.stanford.edu/data/soc-sign-bitcoinotc.html
  Nodes   : 5,573 users after positive-edge filtering
  Edges   : 32,029 positive trust relationships (35,592 raw ratings before filtering)
  Edge def: User A rated User B with a trust score (1-10 = positive trust)
  Algorithm: Louvain Community Detection (python-louvain library)


--------------------------------------------------------------------------------
VIDEO / FINAL CHECKLIST
--------------------------------------------------------------------------------
Before recording the Track B demo video:
  1. Run: streamlit run track_b_dashboard.py
  2. Show the sidebar settings, API source, refresh rate, and alert threshold.
  3. Show the Current Prices cards.
  4. Wait until the rolling line chart has at least 2 data points.
  5. Show the Last Updated timestamp and Connection status.
  6. Briefly explain that red cards/alert log appear when the threshold is crossed.

Do not include the local venv folder in the submission package. Submit source files,
reports, CSV outputs, README, and the dashboard demo/link only.

--------------------------------------------------------------------------------
SUBMISSION DEADLINE: 25 May 2026
================================================================================
