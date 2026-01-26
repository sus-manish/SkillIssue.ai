# SINGULARITY | PARSEC 6.0
## Powered by PATHWAY
---

## Problem Statement
Traditional logistics systems rely on batch processing (updating every 30-60 minutes), which leads to significant inefficiencies:
- Customer Dissatisfaction: Inaccurate ETAs and stale tracking data result in 15-25% lower satisfaction scores.
- Operational Strain: Approximately 30-40% of customer service calls are inquiries about delivery status.
- Financial Impact: Companies face estimated losses of Rs. 1.6 crore to Rs. 4.1 crore per year due to these inefficiencies.
- Routing Issues: Inability to adapt to live traffic or weather leads to higher fuel costs and delayed deliveries.

## Proposed Solution
The solution replaces static tracking with a Real-Time AI Logistics Assistant.

### For Customers
- Interactive Dashboard: Provides live parcel locations, traffic conditions, and driver status.
-AI Support: An LLM-powered assistant capable of answering specific queries, such as how local road closures might affect a delivery.
- Smart Alerts: Proactive notifications for delays or suggestions for safe drop-off locations.

### For Companies
- Dynamic Route Optimization: Automatically reroutes drivers based on live GPS, weather, and traffic data.
- Operational Transparency: Centralized monitoring of every shipment to reduce loss and improve accountability.
- Reduced Costs: Automation of tracking updates and customer service reduces labor and overhead.

## Technical Architecture
The system uses a sophisticated data pipeline powered by the Pathway Streaming Engine.

### Data Pipeline
- Ingestion Layer: Collects GPS streams (Kafka/MQTT), Traffic APIs, Weather feeds, and Order Management SQL databases.
- Processing Layer: Performs stream joins (GPS + Traffic), computes ETAs with rolling windows, and detects anomalies like route deviations.
- Output Layer: Powers live dashboards via WebSockets, sends push notifications, and feeds a Document Store for RAG-based customer queries.

## System Architecture
producer.py → generates orders

pipeline.py → assigns warehouse + vehicle

server.py → serves map UI

browser → displays live simulation

## What this does
This system mimics how companies like Amazon, Flipkart, or Swiggy manage logistics:
- Orders are generated in real time
- Each order is placed within a 50 km radius of a warehouse
- The nearest warehouse is selected
- A delivery vehicle (Bike / Van / Truck) is assigned
- ETA is calculated based on distance
- Deliveries appear on a live map
- Orders disappear once delivered

## Key innovations & Pathway advantages
- Unified RAG: Pathway’s built-in Document Store keeps the AI assistant synchronized with live data automatically, removing the need for an external vector database.
- Scalability: Supports 300+ connectors and maintains data integrity through exactly-once semantics.
- Proven Efficiency: Similar implementations (e.g., La Poste) have shown up to a 50% cost reduction.

## How to run our file
In the main folder->

Paste/type in the terminal: python src/app.py

OR

Inside the src folder->

Paste/type in the terminal: python app.py
