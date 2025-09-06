"""
Author X.Wiedmer
date 29/12/2022

Send several data over UDP to simulate device sending data

"""
import socket
import datetime
import time
import math
import numpy as np

HOST = '127.0.0.1'#'192.168.1.10'
PORT = 8554#7
"""
#client
#client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client: #DGRAM : UDP

	client.connect((HOST, PORT))
	print("Connexion vers {}:{} reussie".format(HOST,PORT))
   
	message = 'Hello, world'
	print('Envoi de :' + message)
	n = client.send(message.encode('utf8'))
	if (n != len(message)):
			print('Erreur envoi.')
	else:
			print ('Envoi ok.')
   
	print('Reception...')
	donnees,addr = client.recvfrom(1024)
	print('Recu : {}'.format(donnees))
   
	print('Deconnexion.')
	client.close()
"""  
 
"""
#server
with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as server: #DGRAM : UDP

	server.bind((HOST, PORT))
	print("Connexion vers {}:{} reussie".format(HOST,PORT))
   
	while(True):
		data,addr = server.recvfrom(1024)
		print("{} : {}".format(addr,data))

		# Sending a reply to client
		#server.sendto(str.encode(""), addr)
"""
"""
#send counter
while 0:
	with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
		client.connect((HOST, PORT))
	   
		message="counter : {}".format(counter)
		n = client.send(message.encode('utf8'))
	   
		donnees = client.recv(1024)
	print('Recu : {}'.format(donnees))
	counter+=1
"""   
# send X words

def sendPacket(values):
	message="\n".join(map(str,values))
	#with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as client:
	with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as client:
		
		client.connect((HOST, PORT))
	   
		#message="counter : {}".format(counter)
		n = client.send(message.encode('utf8'))
	   
		#donnees = client.recv(1024)
		try:
			donnees = client.recv(1024)
			print(donnees)
		except:
			print("no data")
	#print('Recu : {}'.format(donnees))

def sinsig(val,amp=10,freq=1):
	f=amp*np.sin(2*np.pi*freq*val)
	return f
	
tcounter=0
counter=0        
NbOfWords=32
fifocount=0
fifo=[]
clockfreq=1e6#1e6
vcounter=0
try:
	start_time = datetime.datetime.now()
	while 1:
		time.sleep(1/clockfreq)
		stop_time = datetime.datetime.now()
		fifo.append(counter)
		counter+=1
		fifocount+=1
		sine=sinsig(counter*0.002)
		if fifocount>=NbOfWords:
			elapsed=stop_time-start_time
			sendPacket([tcounter]+[vcounter]+[sine]+fifo)
			print(tcounter,vcounter,fifo)
			fifocount=0
			fifo=[]
			tcounter+=1
			vcounter+=1
			if vcounter>32:
				vcounter=0
	   
except KeyboardInterrupt:
	print('Ctrl-c pressed')        

