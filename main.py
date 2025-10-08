import json
import time
import turtle
import urllib.request
import urllib.error
import webbrowser
import geocoder
import socket

# Set a global timeout for all URL requests
socket.setdefaulttimeout(10)

def safe_url_open(url, max_retries=3):
    for attempt in range(max_retries):
        try:
            response = urllib.request.urlopen(url, timeout=10)
            return response
        except (urllib.error.URLError, socket.timeout) as e:
            print(f"Attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                print("Retrying in 2 seconds...")
                time.sleep(2)
            else:
                print("All attempts failed")
                return None

# Get astronaut info with error handling
try:
    url = "http://api.open-notify.org/astros.json"
    response = safe_url_open(url)
    
    if response:
        result = json.loads(response.read())
        file = open("iss.txt", "w")
        file.write("There are currently " + str(result["number"]) + " astronauts on the ISS:\n\n")
        people = result["people"]
        for p in people:
            file.write(p["name"] + " - on board" + "\n")
    else:
        # Fallback data if API fails
        file = open("iss.txt", "w")
        file.write("Could not fetch current astronaut data.\n")
        file.write("Typically there are 7 astronauts on the ISS.\n\n")
        
except Exception as e:
    print(f"Error getting astronaut data: {e}")
    file = open("iss.txt", "w")
    file.write("Error fetching astronaut data.\n\n")

# Get current location with error handling
try:
    g = geocoder.ip('me', timeout=10)
    if g.latlng:
        file.write("\nYour current location is: " + str(g.latlng) + "\n")
    else:
        file.write("\nCould not determine your current location\n")
        
except Exception as e:
    print(f"Error getting location: {e}")
    file.write("\nCould not determine your current location\n")

file.close()
webbrowser.open("iss.txt")

# Setup turtle screen for faster animation
screen = turtle.Screen()
screen.setup(1280, 600)
screen.setworldcoordinates(-180, -90, 180, 90)

# Faster animation settings
screen.tracer(0, 0)  # Turn off animation delay completely

# Load background
try:
    screen.bgpic("world.gif")
except:
    print("Warning: Could not load world.gif")
    screen.bgcolor("blue")

# Create ISS turtle
iss = turtle.Turtle()

try:
    screen.register_shape("download.gif")
    iss.shape("download.gif")
    # Make ISS smaller
    iss.turtlesize(0.2, 0.2)  # Even smaller - 20% of original size
except:
    print("Warning: Could not load download.gif, using default turtle shape")
    iss.shape("triangle")  # Using triangle instead of circle for better visibility
    iss.color("white")
    iss.turtlesize(0.4, 0.4)

iss.setheading(45)
iss.penup()

input('Press Enter to start tracking ISS...')

# Previous position for smooth movement
prev_lon, prev_lat = 0, 0

# ISS tracking loop with real-time movement
while True:
    try:
        url = "http://api.open-notify.org/iss-now.json"
        response = safe_url_open(url)
        
        if response:
            result = json.loads(response.read())
            location = result["iss_position"]
            lat = float(location["latitude"])
            lon = float(location["longitude"])
            
            print(f"ISS Position: Lat {lat:.2f}, Lon {lon:.2f}")
            
            # Calculate movement direction for realistic rotation
            if prev_lon != 0 and prev_lat != 0:
                # Calculate angle based on movement direction
                dx = lon - prev_lon
                dy = lat - prev_lat
                if dx != 0 or dy != 0:
                    # Set heading based on movement direction (in degrees)
                    angle = turtle.towards(lon, lat)
                    iss.setheading(angle)
            
            # Move to new position
            iss.goto(lon, lat)
            
            # Update screen immediately
            screen.update()
            
            # Store current position for next calculation
            prev_lon, prev_lat = lon, lat
            
        else:
            print("Failed to get ISS position, retrying...")
            
    except Exception as e:
        print(f"Error in tracking loop: {e}")
    
    time.sleep(1)  # Update every second for real-time feel