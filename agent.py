import psutil   
import requests 
import time     
import socket   


API_URL = "http://127.0.0.1:8000/log" 
INTERVAL = 5 

HOSTNAME = socket.gethostname()

print(f"Agent started on {HOSTNAME}. Monitoring every {INTERVAL} seconds...")


while True:
    try:
        #get CPu usage and blocks every 0.5s
        cpu_usage = psutil.cpu_percent(interval=0.5)
        
        #measures ram usage
        memory_info = psutil.virtual_memory()
        ram_usage = memory_info.percent
        
        #creates the packet that will get sent to frontend
        packet = {
            "server_id": HOSTNAME,
            "cpu": cpu_usage,
            "ram": ram_usage
        }

        print(f"Sending: {packet}...", end=" ")
        
        response = requests.post(API_URL, json=packet)
        
        # Check if the server said ok
        if response.status_code == 200:
            print("Success!")
        else:
            print(f"Server Error: {response.status_code}")

    except requests.exceptions.ConnectionError:
        # checks is backend is offline
        print("Connection Refused (Is the Backend running?)")
    except Exception as e:
        print(f"error: {e}")

    time.sleep(INTERVAL)