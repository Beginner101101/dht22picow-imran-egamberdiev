#Libraries.

import dht
import machine
import time
import network
import socket
from umqtt.simple import MQTTClient


#FoCar pins.

sensor = dht.DHT22(machine.Pin(21))
led = machine.Pin("LED", machine.Pin.OUT)


#Network and Wi-Fi configurations.

SSID = "Jimmy"
PASSWORD = "HowYouDoing"

wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.connect(SSID, PASSWORD)

print("Connecting to a network...")
print("")

while not wlan.isconnected():
    time.sleep(1)

ip = wlan.ifconfig()[0]

print("IP-osoite: ", ip)
print("")
print("")


#The server.

addr = socket.getaddrinfo("0.0.0.0", 80)[0][-1]
server = socket.socket()
server.bind(addr)
server.listen(1)


#The callback function.

def sub_cb(topic, msg):
    print((topic, msg))


#MQTT client and broker.

client = MQTTClient(
    b"picow",
    "iot.research.hamk.fi",
    keepalive = 60
)


#Assigns sub_cb to be used when a message arrives.
client.set_callback(sub_cb)


#Connects the client to the MQTT server.
client.connect()


#Subscribes to the topics.

client.subscribe(b"HAMK/Fo/DHT22/2606591/temperature")
client.subscribe(b"HAMK/Fo/DHT22/2606591/humidity")


#While loop that uses the sensor to repeatedly scan and send the data if requested.

while True:
    #Monitors the temperature and humidity.

    sensor.measure()

    temperature = sensor.temperature()
    humidity = sensor.humidity()
    

    print(temperature)
    print("")

    print(humidity)
    print("")
    print("")
    print("")


    time.sleep(10)


    #The html page.

    conn, addr = server.accept()
    request = conn.recv(1024).decode()

    html = """
    <html>
     <body>
      <h1>Pico W</h1>
      <p>IP address: """ + ip + """</p>
      <p><a href="/send/readings"><button>LED on</button></a></p>
     </body>
    </html>
    """


    conn.send("HTTP/1.1 200 OK\r\n")
    conn.send("Content-Type: text/html\r\n\r\n")
    conn.send(html)


    conn.close()


    #Button function that sends MQTT messages.

    if "GET /send/readings" in request:
        #Publishes to the MQTT topics.

        client.publish(
            b"HAMK/Fo/DHT22/2606591/temperature",
            b"The temperature has changed."
        )


        client.publish(
            b"HAMK/Fo/DHT22/2606591/humidity",
            b"The humidity has changed."
        )


        print("An MQTT message regarding temperature was sent.")
        print("")

        print("An MQTT message regarding humidity was sent.")
        print("")
        print("")


        #Turns the LED of the Pico W on and off briefly.

        led.on()
        time.sleep(2)
        led.off()
        time.sleep(2)
    else:
        print("Nothing was sent to the MQTT topics. An error occurred.")
        print("")
        print("")


    #Waits for the messages from the topics.
        
    client.wait_msg()