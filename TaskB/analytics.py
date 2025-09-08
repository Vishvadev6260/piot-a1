import sqlite3
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd

# Connect to the SQLite DB
conn = sqlite3.connect('/home/pi/piot-a1/envirotrack.db')
cursor = conn.cursor()

# Query to get the last 100 entries for analysis
cursor.execute("SELECT ts, temperature, humidity, pressure FROM sensor_data ORDER BY id DESC LIMIT 100")
data = cursor.fetchall()

# Convert to pandas DataFrame for easier manipulation
df = pd.DataFrame(data, columns=["Timestamp", "Temperature", "Humidity", "Pressure"])

# Convert timestamp to datetime for better plotting
df['Timestamp'] = pd.to_datetime(df['Timestamp'])

# Plot 1: Line Plot of Temperature over Time
plt.figure(figsize=(10,6))
plt.plot(df['Timestamp'], df['Temperature'], label='Temperature (°C)', color='tab:red')
plt.xticks(rotation=45)
plt.xlabel('Timestamp')
plt.ylabel('Temperature (°C)')
plt.title('Temperature over Time')
plt.tight_layout()
plt.savefig('/home/pi/piot-a1/TaskB/temperature_time.png')  # Save as PNG file
plt.close()

# Plot 2: Scatter Plot of Humidity vs Pressure
plt.figure(figsize=(10,6))
sns.scatterplot(x='Humidity', y='Pressure', data=df, hue='Humidity', palette='coolwarm')
plt.xlabel('Humidity (%)')
plt.ylabel('Pressure (hPa)')
plt.title('Humidity vs Pressure')
plt.tight_layout()
plt.savefig('/home/pi/piot-a1/TaskB/humidity_pressure.png')  # Save as PNG file
plt.close()

# Optional: Plot 3 - Temperature vs Humidity (Scatter Plot)
plt.figure(figsize=(10,6))
sns.scatterplot(x='Temperature', y='Humidity', data=df, hue='Temperature', palette='coolwarm')
plt.xlabel('Temperature (°C)')
plt.ylabel('Humidity (%)')
plt.title('Temperature vs Humidity')
plt.tight_layout()
plt.savefig('/home/pi/piot-a1/TaskB/temperature_humidity.png')  # Save as PNG file
plt.close()

# Optional: Plot 4 - Temperature, Humidity, and Pressure in a Single Plot
plt.figure(figsize=(10,6))
plt.plot(df['Timestamp'], df['Temperature'], label='Temperature (°C)', color='tab:red')
plt.plot(df['Timestamp'], df['Humidity'], label='Humidity (%)', color='tab:blue')
plt.plot(df['Timestamp'], df['Pressure'], label='Pressure (hPa)', color='tab:green')
plt.xticks(rotation=45)
plt.xlabel('Timestamp')
plt.ylabel('Values')
plt.title('Temperature, Humidity, and Pressure over Time')
plt.legend()
plt.tight_layout()
plt.savefig('/home/pi/piot-a1/TaskB/temp_humidity_pressure.png')  # Save as PNG file
plt.close()

# Close the database connection
conn.close()

print("Plots saved to TaskB folder.")
