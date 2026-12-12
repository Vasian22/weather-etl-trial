import requests
API_URL = "https://api.open-meteo.com/v1/forecast"
CITIES = {
    "Chennai" : (13.08,80.27),
    "Bengaluru" : (12.97,77.59),
    "Mumbai" : (19.07,72.87),
}
def fetch_city(city,lat,lon):
    params = {
        "latitude": lat,
        "longitude": lon,
        "hourly": "temperature_2m,relative_humidity_2m,precipitation",
        "timezone": "Asia/Kolkata",
        "past_days": 3,}
    response = requests.get(API_URL, params=params,timeout =30)
    response.raise_for_status()
    hourly = response.json()["hourly"]
    rows = []
    for t,temp,hum,prec in zip(hourly["time"],hourly["temperature_2m"],hourly["relative_humidity_2m"],hourly["precipitation"]):
        rows.append([city,t,temp,hum,prec])
    return rows

if __name__ == "__main__":
    for city, (lat, lon) in CITIES.items():
        rows = fetch_city(city, lat, lon)
        print(city, len(rows), rows[:3])