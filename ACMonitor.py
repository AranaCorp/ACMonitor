#!/usr/bin/python3
# -*-coding:Utf-8 -*
"""
Created on Thu Nov 17 16:59:13 2022

@author: X.Wiedmer

AC windows
Define the application window

run tcpserver to test
"""
import sys,os
#from PyQt5.QtWidgets import *
#from PyQt5.QtCore import *
#from PyQt5.QtGui import *
from PySide6.QtWidgets import *
from PySide6.QtCore import *
from PySide6.QtGui import *
pyqtSignal=Signal #translate pyqt to Pyside
pyqtSlot = Slot
QRegExp=QRegularExpression
QRegExpValidator=QRegularExpressionValidator
import time

from src.SignalContainer import *
from src.VideoContainer import *
"""
App configuration
"""
__title__="ACMonitor"
__version__="v0.1"


HOST = '127.0.0.1'#'192.168.1.34'#'192.168.1.10'
PORT = 8554#7

#utils
# function get_ip_address 
def get_ip_address():
	"""get host ip address"""
	ip_address = '';
	s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
	s.connect(("8.8.8.8",80))
	ip_address = s.getsockname()[0]
	s.close()
	return ip_address

def split(a, n):
    k, m = divmod(len(a), n)
    return [a[i*k+min(i, m):(i+1)*k+min(i+1, m)] for i in range(n)]

#define application
class ACModel(QThread):
	""""""
	debugSignal=pyqtSignal(str) #define debug signal
	def __init__(self):
		super(ACModel, self).__init__()
		self._isRunning=True
		self.quit_flag = False
		self.msgToEmit=""

	def run(self):
		while self._isRunning:
			if not self.quit_flag:
				self.read()
				#time.sleep(1)
			else:
				self.close()
				break

		self.quit()
		self.exit()
		#self.wait()

	def connec(self,addr='COM5',port=9600):
		print("Started")
		self._isRunning=True
		self.quit_flag=False
		#self.debugSignal.emit(">> connected to {}:{}".format(addr,port) )
	   
	def read(self):
		print('123')
		self.debugSignal.emit('123')
		time.sleep(1)
	   
	def write(self,msg):
		if msg!="": self.msgToEmit=msg
   
	def close(self):
		#print("Stopped")
		self._isRunning=False
		self.quit_flag=True
		

import serial,serial.tools.list_ports

def find_USB_device(USB_DEV_NAME=None):
	myports = [tuple(p) for p in list(serial.tools.list_ports.comports())]
	#print(myports)
	usb_port_list = [p[0] for p in myports]
	usb_device_list = [p[1] for p in myports]
	#print(usb_device_list)

	if USB_DEV_NAME is None:
		return myports
	else:
		USB_DEV_NAME=str(USB_DEV_NAME).replace("'","").replace("b","")
		for device in usb_device_list:
			print("{} -> {}".format(USB_DEV_NAME,device))
			print(USB_DEV_NAME in device)
			if USB_DEV_NAME in device:
				print(device)
				usb_id = device[device.index("COM"):device.index("COM")+4]

				print("{} port is {}".format(USB_DEV_NAME,usb_id))
				return usb_id

class SerialModel(ACModel):
	def __init__(self):
		super(SerialModel, self).__init__()    
		self.portlist=find_USB_device()
		self.items=[p[0] for p in self.portlist]#["COM1","COM2"]
		self.serial=None

	def connec(self,addr='COM5',port=9600):
		super().connec(addr,port)
		#with serial.Serial(self.typeBox.currentText(), 115200, timeout=1) as self.serial:
		if self.serial is None:
			self.debugSignal.emit('starting up on {} ({})'.format(addr,port))
			self.serial=serial.Serial(addr, port, timeout=1)
			#time.sleep(0.05)
			#self.serial.write(b'hello')
			answer=self.read()
			if answer!="":
				#self.desc.setText(self.desc.toPlainText()+"\n>> Connected!\n"+answer)
				self.debugSignal.emit(">> {} Connected!\n".format(addr))
		else:
			self.serial.close()
			self.serial=serial.Serial(addr, port, timeout=1)
			self.debugSignal.emit(">> {} already Opened!\n".format(addr))
			answer=self.read()
			

	def read(self):
		#self.serial.flush() # it is buffering. required to get the data out *now*
		answer=""
		while  self.serial.inWaiting()>0: #self.serial.readable() and
			answer = str(self.serial.readline()).replace("\\r","").replace("\\n","").replace("'","").replace("b","")
			self.debugSignal.emit(str(answer))
			#print(self.serial.inWaiting())
		#self.desc.setText(self.desc.toPlainText()+"\n"+answer)
		if self.msgToEmit != "": self.serial.write(self.msgToEmit.encode())
		#return answer

	def close(self):
		super().close()
		if self.serial: self.serial.close()

import socket
class EthModel(ACModel):
	"""Handle Ethernet connexion with remote device and connect to interface EthInterface"""
   
	def __init__(self):
		super(EthModel, self).__init__()
		self.sock=None
		# Create a TCP/IP socket
		#self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM) work with tcpclient
		#self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM) #worls with esp8266 udp client
		#self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
		

		
	def connec(self,addr='192.168.1.10',port=7):
		super().connec(addr,port)
		self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM) #worls with esp8266 udp client
		self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
		self.sock.bind((addr,port))
		# Listen for incoming connections
		#self.sock.listen(1) #stream
		
		#print('starting up on {} port {}'.format(addr,port))
		self.debugSignal.emit('starting up on {} port {}'.format(addr,port))
		
		self._isRunning=True
	
	def read(self):
		while self._isRunning:
			#data = self.sock.recv(1024)
			try:
				data, addr = self.sock.recvfrom(1024)
				#print(data)
			except:
				data=False
				print("unable to stop socket before reading")
			
			if not data:
				print("no data > break loop")
				break
			
			if self.msgToEmit!="":
				self.sock.sendto(self.msgToEmit.encode('utf-8'),addr)
				self.msgToEmit="" #clear message
			else:
				self.sock.sendto("received OK".encode('utf-8'),addr) #send dummy to avoid recv block
			self.debugSignal.emit(str(data))

				


	def close(self):
		super().close()
		if self.sock: self.sock.close()
		

#define GUI
class AcFrame(QFrame):
	""" Describe generic frame for all applications """
	debugSignal=pyqtSignal(str) #define debug signal
   
	def __init__(self,parent=None):
		super(AcFrame,self).__init__(parent)
		self.desc=""
   
		#define style
		#self.setStyleSheet("AcFrame{background-color: white;border: 1px solid green;border-radius: 0px;}")
		self.model=None
		self.grid=QGridLayout()
		self.setLayout(self.grid)
	   
		self.defineWidgets()
	   
	def defineWidgets(self):   
		#dummy model
		self.model=ACModel()     
		btn1=QPushButton("Test")
		btn1.clicked.connect(self.clicked)
	   
		self.grid.addWidget(btn1,0,0)
	   
	def debug(self,msg):
		sender = self.sender()
		#self.debugSignal.emit(sender.__class__.__name__+" : "+msg)
		self.debugSignal.emit(msg)
	   
	def clicked(self):
		sender = self.sender()
		if sender.__class__.__name__=="QPushButton":
			self.debugSignal.emit(sender.text()+ " clicked")
		if sender.__class__.__name__=="QComboBox":
			self.debugSignal.emit(sender.currentText()+ " selected")
			
	def stop(self):
		if self.model: self.model.close()

class AcButton(QPushButton):
	debugSignal = pyqtSignal(str)
	def __init__(self,parent,desc=""):
		super(AcButton,self).__init__(parent)
		self.desc=desc
	
	def enterEvent(self,event):
		#print(self.text())	
		self.debugSignal.emit(self.text()+ ": "+self.desc)
	   
class SerialMonitor(AcFrame):
	   
	def __init__(self,parent=None):
		super(SerialMonitor,self).__init__(parent)
		self.title = "Serial Monitor"
		self.desc = "Monitor data exhange over Serial port"
   
	def defineWidgets(self):
		self.model = SerialModel()
		self.model.debugSignal.connect(self.read)
		#self.setStyleSheet("""QGroupBox{background-color:white;border: 1px solid green;border-radius: 4px;}
		#QGroupBox::title {padding:1 5px;}""")
			   
		#groupbox widget container
		self.grp=QGroupBox(self)
		self.grp.setTitle("Connection Configuration")
	   
		self.fields=QGridLayout()
		self.grp.setLayout(self.fields)
		self.grid.addWidget(self.grp,0,0)
	   
		#Define widget UI
		#label
		self.selectlbl = QLabel("Select port:")
		#combobox
		self.typeBox=QComboBox()
		self.typeBox.addItems(self.model.items)#["COM1","COM2"])#database getMotionType()
		self.typeBox.setCurrentIndex(self.typeBox.count()-1)
		self.typeBox.currentTextChanged.connect(self.clicked)
	   
	   
		self.baudBox=QComboBox()
		self.baudBox.addItems(["110", "300", "600", "1200", "2400", "4800", "9600", "14400", "19200", "38400", "57600", "115200", "128000","256000"])#database getMotionType()
		self.baudBox.setCurrentIndex(11)
		self.baudBox.currentTextChanged.connect(self.clicked)
	   
		#btn
		self.button = QPushButton("Connect")
		self.button.clicked.connect(self.clicked)
		self.button.clicked.connect(self.connec)
	   
		sendBtn = QPushButton("send")
		sendBtn.clicked.connect(self.clicked)
		sendBtn.clicked.connect(self.send)
	   
		titlelbl=  QLabel("Enter")
		self.edit = QLineEdit("")
		consolelbl=QLabel("Console")
		self.console = QTextEdit("")
		self.console.setReadOnly(True) #.setDisabled(True)
		   
		#row, column[, rowSpan=1[, columnSpan=1[
		self.fields.addWidget(self.selectlbl,0,0,1,1)
		self.fields.addWidget(self.typeBox,0,1,1,2)
		self.fields.addWidget(self.baudBox,0,3,1,1)
	   
		self.fields.addWidget(self.button,0,4,1,1)
	   
		self.fields.addWidget(titlelbl,1,0,1,1)
		self.fields.addWidget(self.edit,1,1,1,3)
		self.fields.addWidget(sendBtn,1,4,1,1)
		self.fields.addWidget(consolelbl,2,0,1,1,Qt.AlignTop)#Qt.AlignmentFlag.AlignTop)
		self.fields.addWidget(self.console,2,1,1,3)

	def connec(self):
		
		if True:#self.model is None:
			if self.button.text() == "Connect":
				self.console.clear() # only when connect as we want to be able to read back previous run
				self.console.setText(">> trying to connect to {}:{} ...".format(self.typeBox.currentText(),self.baudBox.currentText()))

				
				self.button.setText("Stop")
				self.model.connec(self.typeBox.currentText(),int(self.baudBox.currentText()))
				self.model.start()
			else:
				#print("Stopped")
				self.model.close()#self.model.wait()
				self.button.setText("Connect")
				#self.desc.setText(">> deconnect {} : {} ...".format(self.typeBox.currentText(),self.baudBox.currentText()))


	def read(self,msg):
		self.console.setText(self.console.toPlainText()+msg+"\n")
		self.console.verticalScrollBar().setValue(self.console.verticalScrollBar().maximum());

	def send(self):
		if self.edit.text() != "":
			#self.sent.setText(self.sent.toPlainText()+self.edit.text()+"\n")
			if self.model is not None:
				self.model.write(self.edit.text())      


class EthernetMonitor(AcFrame):
	   
	def __init__(self,parent=None,model=None):
		super(EthernetMonitor,self).__init__(parent)
		self.title = 'Ethernet Interface'
		self.desc = " connect to Ethernet Interface and display data exchanged "
   
	def defineWidgets(self):
		self.model=EthModel()
		self.model.debugSignal.connect(self.read)
		#self.setStyleSheet("""QGroupBox{background-color:white;border: 1px solid green;border-radius: 4px;}
		#QGroupBox::title {padding:1 5px;}""")
			   
		#grooupbox widget container
		self.grp=QGroupBox(self)
		self.grp.setTitle("Connection Configuration")
	   
		self.fields=QGridLayout()
		self.grp.setLayout(self.fields)
		self.grid.addWidget(self.grp,0,0)
	   
		#Define widget UI
		#validator
		ipRange = "(?:[0-1]?[0-9]?[0-9]|2[0-4][0-9]|25[0-5])"   # Part of the regular expression
		# Regulare expression
		ipRegex = QRegExp("^" + ipRange + "\\." + ipRange + "\\." + ipRange + "\\." + ipRange + "$")
		ipValidator = QRegExpValidator(ipRegex, self)  
	   
		#label
		self.selectlbl = QLabel("IP Address:")
		self.typeBox = QLineEdit(HOST)
		#self.typeBox.setInputMask("0.0.0.0");
		self.typeBox.setValidator(ipValidator);
	   
		self.baudlbl = QLabel("Port:")
		self.baudBox = QLineEdit("{}".format(PORT))
	   
		#btn
		self.button = QPushButton("Connect")
		self.button.clicked.connect(self.clicked)
		self.button.clicked.connect(self.connec)
	   
		sendBtn = QPushButton("send")
		sendBtn.clicked.connect(self.clicked)
		sendBtn.clicked.connect(self.send)
	   
		titlelbl=  QLabel("Enter")
		self.edit = QLineEdit("")
		sentlbl=QLabel("Sent")
		self.sent = QTextEdit("")
		self.sent.setReadOnly(True) #.setDisabled(True)
		consolelbl=QLabel("Console")
		self.console = QTextEdit("")
		self.console.setReadOnly(True) #.setDisabled(True)
		   
		#row, column[, rowSpan=1[, columnSpan=1[
		self.fields.addWidget(self.selectlbl,0,0,1,1)
		self.fields.addWidget(self.typeBox,0,1,1,1)
		self.fields.addWidget(self.baudlbl,0,2,1,1)
		self.fields.addWidget(self.baudBox,0,3,1,1)
	   
		self.fields.addWidget(self.button,0,4,1,1)
	   
		self.fields.addWidget(titlelbl,1,0,1,1)
		self.fields.addWidget(self.edit,1,1,1,3)
		self.fields.addWidget(sendBtn,1,4,1,1)
	   
		self.fields.addWidget(sentlbl,2,0,1,1,Qt.AlignTop)#Qt.AlignmentFlag.AlignTop)
		self.fields.addWidget(self.sent,2,1,1,3)  
		self.fields.addWidget(consolelbl,3,0,1,1,Qt.AlignTop)#Qt.AlignmentFlag.AlignTop)
		self.fields.addWidget(self.console,3,1,1,3)      
	   
	def connec(self):        
		if True:#self.model is None:
			if self.button.text() == "Connect":
				self.console.clear()
				self.sent.clear()
				self.console.setText(">> trying to connect to address {} on port {} ...\n".format(self.typeBox.text(),self.baudBox.text()))

				#print("Started")
				self.button.setText("Stop")
				#self.model = EthModel()#ACModel()
				print((self.typeBox.text(),int(self.baudBox.text())))
				self.model.connec(self.typeBox.text(),int(self.baudBox.text()))
				self.model.start()
			else:
				self.model.quit_flag = True
				#print("Stop sent")
				self.model.close()#self.model.wait()
				#print("Stopped")
				self.button.setText("Connect")
				self.console.setText(">> deconnect address {} on port {} ...".format(self.typeBox.text(),self.baudBox.text()))
				
   
	def read(self,msg):
		self.console.setText(self.console.toPlainText()+msg+"\n")
		self.console.verticalScrollBar().setValue(self.console.verticalScrollBar().maximum());
	   
				   
	def send(self):
		if self.edit.text() != "":
			self.sent.setText(self.sent.toPlainText()+self.edit.text()+"\n")
		   
			if self.model is not None:
				self.model.write(self.edit.text())


class EthernetOscilloscope(AcFrame):
	   
	def __init__(self,parent=None,model=None):
		super(EthernetOscilloscope,self).__init__(parent)
		self.title = 'Ethernet Oscillo'
		self.desc = " connect to IP address and display signals send over Ethernet"

   
	def defineWidgets(self):
		self.model=EthModel()
		self.model.debugSignal.connect(self.read)
		#self.setStyleSheet("""QGroupBox{background-color:white;border: 1px solid green;border-radius: 4px;}
		#QGroupBox::title {padding:1 5px;}""")
			   
		#grooupbox widget container
		self.grp=QGroupBox(self)
		self.grp.setTitle("Connection Configuration")
	   
		self.fields=QGridLayout()
		self.grp.setLayout(self.fields)
		self.grid.addWidget(self.grp,0,0)
	   
		#Define widget UI
		#validator
		ipRange = "(?:[0-1]?[0-9]?[0-9]|2[0-4][0-9]|25[0-5])"   # Part of the regular expression
		# Regulare expression
		ipRegex = QRegExp("^" + ipRange + "\\." + ipRange + "\\." + ipRange + "\\." + ipRange + "$")
		ipValidator = QRegExpValidator(ipRegex, self)  
	   
		#label
		self.selectlbl = QLabel("IP Address:")
		self.typeBox = QLineEdit(HOST)
		#self.typeBox.setInputMask("0.0.0.0");
		self.typeBox.setValidator(ipValidator);
	   
		self.baudlbl = QLabel("Port:")
		self.baudBox = QLineEdit("{}".format(PORT))
	   
		#btn
		self.button = QPushButton("Connect")
		self.button.clicked.connect(self.clicked)
		self.button.clicked.connect(self.connec)
	   
		sendBtn = QPushButton("send")
		sendBtn.clicked.connect(self.clicked)
		sendBtn.clicked.connect(self.send)
	   
		titlelbl=  QLabel("Enter")
		self.edit = QLineEdit("")
		
		self.savew=FileSaver()	
		self.savew.setEnabled(False)	
		self.signaldisp = SignalsContainer()
		   
		#row, column[, rowSpan=1[, columnSpan=1[
		self.fields.addWidget(self.selectlbl,0,0,1,1)
		self.fields.addWidget(self.typeBox,0,1,1,1)
		self.fields.addWidget(self.baudlbl,0,2,1,1)
		self.fields.addWidget(self.baudBox,0,3,1,1)
	   
		self.fields.addWidget(self.button,0,4,1,1)
	   
		self.fields.addWidget(titlelbl,1,0,1,1)
		self.fields.addWidget(self.edit,1,1,1,3)
		self.fields.addWidget(sendBtn,1,4,1,1)
		
		self.fields.addWidget(self.savew,2,0,1,6)
		
		self.fields.addWidget(self.signaldisp,3,0,1,6)      
	   
	def connec(self):        
		if True:#self.model is None:
			if self.button.text() == "Connect":

				#print("Started")
				self.button.setText("Stop")
				#self.model = EthModel()#ACModel()
				#print((self.typeBox.text(),int(self.baudBox.text())))
				self.model.connec(self.typeBox.text(),int(self.baudBox.text()))
				self.model.start()
				self.savew.setEnabled(True)
			else:
				self.model.quit_flag = True
				#print("Stop sent")
				self.model.close()#self.model.wait()
				#print("Stopped")
				self.button.setText("Connect")
				self.savew.setEnabled(False)
				#self.savew.stop()
				
   
	def read(self,msg):
		msg=msg.replace("'","").replace("b","").split('\\n')
		data=[float(i) for i in msg]
		dtime=data[0]
		data.pop(0) #remove time from array
		self.nbPoints=1
		if self.nbPoints==1:
			print(data)
			self.signaldisp.setData(dtime,data)
		else:
			#print("-----------------------------------------------------------------------------------------")
				
			datasList=split(data, self.nbPoints)
			print(datasList)
			for i in range(self.nbPoints):
				dataToSend=[]
				for j in range(len(datasList)):
					dataToSend.append(datasList[j][i])
				self.signaldisp.setData(dtime,dataToSend)
				#self.savew.saveData(dtime,dataToSend)
				
		#print(self.signaldisp.sigstate)
		#print([d for k,d in enumerate(data) if self.signaldisp.sigstate[0] is True])
		#newList=[d for k,d in enumerate(data) if self.signaldisp.sigstate[k] is True]
		#self.savew.saveData(dtime,newList)
		
	   
				   
	def send(self):
		if self.edit.text() != "":
			#self.sent.setText(self.sent.toPlainText()+self.edit.text()+"\n")
		   
			if self.model is not None:
				self.model.write(self.edit.text())
				
	def stop(self):
		self.model.close()

# Generic menu frame

class ChoiceMenu(AcFrame):	
	#choiceSignal  = pyqtSignal(str) 
	def __init__(self,parent=None):
		super(ChoiceMenu,self).__init__(parent)
		self.title = 'Choose interface'
		
		#self.defineWidgets()

   
	def defineWidgets(self):
		self.btn_layout=QVBoxLayout()#QGridLayout()
		self.grid.addLayout(self.btn_layout,0,0,1,1)
		#self.setLayout(self.layout)
		
		# create widget
		#choices=["SerialMonitor","EthernetMonitor","EthernetOscilloscope","VideoContainer"]
		choices=[SerialMonitor,EthernetMonitor,EthernetOscilloscope,VideoContainer]
		self.choicesBtn=[]
		for i,ch in enumerate(choices):
			self.choicesBtn.append(AcButton(choices[i]().__class__.__name__,choices[i]().desc))
			self.choicesBtn[i].clicked.connect(self.choice)
			self.choicesBtn[i].debugSignal.connect(self.debug)
			self.btn_layout.addWidget(self.choicesBtn[i])
		self.show()
		
	def choice(self):
		sender = self.sender()
		self.debugSignal.emit(sender.text()+ " selected")
		#self.choiceSignal.emit(sender.text())
		
			
		
# Generic app container     
# #app style
def resource_path(relative_path):
	""" Get absolute path to resource, works for dev and for PyInstaller """
	try:
		# PyInstaller creates a temp folder and stores path in _MEIPASS
		base_path = sys._MEIPASS
	except Exception:
		base_path = os.path.abspath(".")

	return os.path.join(base_path, relative_path)
	
style_path = resource_path("resources\\ac_style.txt")
__icon__=resource_path("resources/logo-100.png")
acgreen="#3aaa35"
acgrey="#70706F"

def getAppStyleSheet():
	appStyleSheet=open(style_path).read()
	appStyleSheet=appStyleSheet.replace("#19232D","#565656") #background1
	appStyleSheet=appStyleSheet.replace("#32414B",acgrey) #background2
	appStyleSheet=appStyleSheet.replace("#148CD2",acgreen) #hover
	appStyleSheet=appStyleSheet.replace("#1464A0","#2d8329") #selected
	appStyleSheet=appStyleSheet.replace("#505F69","#4a4a49") #pushbutton
	return appStyleSheet

class AcApp(QMainWindow):

	def __init__(self,title='AcApp',mainFrame=QFrame):
		super().__init__()
		
		self.mainFrame=mainFrame()
		self.title=title+' '+ __version__ + ' - ' + self.mainFrame.title
		self.initUI()

	def initUI(self):        
		self.setCentralWidget(self.mainFrame)
	   
		#connect signals
		self.mainFrame.debugSignal.connect(self.debugMsg)
	   
		#General configuration
		#self.resize(self.width, self.height)
		self.setWindowTitle(self.title)
		self.setGeometry(300, 300, 850, 450)
		self.setWindowIcon(QIcon(__icon__))
	   
		#Debug bar
		self.statusBar()
		self.statusBar().showMessage('Display debug messages')
	   
		self.show()

	def choiceUI(self):
		"""should be remove from this function"""

		

		
	def debugMsg(self,val):
		if "selected" in val: #use debug signal to capture buttons
			val=val.replace(" selected","")
			interf_class = globals()[val] #get class from string
			self.mainFrame=interf_class() # change main frame
			self.initUI() #rebuild AcApp
		else:		
			self.statusBar().showMessage(val)
   


	   
def main():
	app = QApplication(sys.argv)
	app.setQuitOnLastWindowClosed(True)
	app.setStyleSheet(getAppStyleSheet()); #set style according to file 
	#ex = AcApp(__title__)
	#ex = AcApp(__title__,AcFrame)
	#ex = ChoiceMenu()
	ex = AcApp(__title__,ChoiceMenu)
	
	#ex = AcApp(__title__,SerialMonitor)
	#ex = AcApp(__title__,EthernetMonitor)
	#ex = AcApp(__title__,EthernetOscilloscope)
	#ex = AcApp(__title__,VideoContainer)
	#app.aboutToQuit.connect(ex.mainFrame.stop)
	#app.quit()
	sys.exit(app.exec())

	   
if __name__ == '__main__':
	main()
