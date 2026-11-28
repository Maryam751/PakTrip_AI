# User Guide — PakTrip AI

## 1. Opening the Application
Launch Streamlit from the `PakTrip_AI` directory:
```powershell
.\.venv\Scripts\streamlit.exe run app.py
```
Use the left sidebar to switch between all 8 pages.

## 2. Exploring the Home Page
- View the **PakTrip AI** hero section, core features, and workflow overview.
- Browse the 15+ popular Pakistani destination cards (Hunza, Skardu, Swat, Murree, Naran, Kaghan, Chitral, Gilgit, Lahore, Islamabad, Karachi, Gwadar, Neelum Valley, Ziarat, Fairy Meadows).
- Click **Plan `<Destination>` Trip** on any card or **Start Planning** to jump directly to the Trip Planner.

## 3. Planning a Trip
1. Open **Plan Your Trip**.
2. Choose your **Starting Location** and **Destination** (Pakistan only).
3. Select **Start Date**, **End Date**, **Number of Travelers**, and **Total Group Budget (PKR)**.
4. Pick your **Travel Style**, **Accommodation**, **Transportation**, **Route Search Algorithm**, and **Interests**.
5. Click **Generate My Trip**.

## 4. Reviewing Your Itinerary & Budget
On **My Itinerary**, inspect:
- **Day-by-Day Itinerary**: Time-slotted activities grouped by proximity.
- **Budget Planner**: Estimated breakdown (Transportation, Accommodation, Food, Activities, Other), per-person cost, and cost-saving suggestions if over budget. *(All prices are estimated sample PKR rates.)*
- **Trip Map**: Interactive Folium map showing your route and daily stops.
- **Weather Outlook**: Live OpenWeatherMap/Open-Meteo forecast if reachable, or a clear unavailable notice plus seasonal guide.
- Click **Save Trip to My Trips** to store it in SQLite.

## 5. Finding & Comparing Routes
1. Open **Route Explorer**.
2. Choose a starting city and destination.
3. Choose **Compare Both**, **Dijkstra's Algorithm**, or **A* Search**.
4. Optionally check **Also query OSRM public driving API** for real road geometry overlay.
5. Click **Calculate Route** to view the comparison table, bar chart, and interactive Folium route map.

## 6. Exploring the Pakistan Map
1. Open **Explore Pakistan**.
2. Filter destinations by **Region** or **Category**.
3. Inspect attraction details, coordinates, and best season.
4. Click **Bookmark Place** to save to SQLite or **Plan Trip Here** to create an itinerary.

## 7. Chatting with the AI Agent
1. Open **AI Travel Chat**.
2. Ask natural-language requests such as:
   - *"Plan a 4-day trip to Swat for 3 people with a budget of Rs. 60,000. We are travelling from Lahore and like nature and adventure."*
   - *"Make the current trip more affordable."*
   - *"Find the shortest route from Islamabad to Skardu using A*."*
3. Expand **Tools Executed** under any response to verify the exact Python tools the agent ran.

## 8. Managing Saved Trips
Open **My Trips** to view, reopen into **My Itinerary**, edit titles/budgets/notes, or delete saved trips and bookmarked destinations.
