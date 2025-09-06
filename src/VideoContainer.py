#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Created on Thu Nov 17 16:59:13 2022

@author: X.Wiedmer

VideoContainer
Define an OpenCv container widget that can read video stream from source

pip install opencv
pip install PySide6
pip install numpy
pip install pyqtgraph

usb cam 0 -
udp cam udp://127.0.0.1:8554
ip cam rtsp://kSjOKUMx:Os9L4J8pRvLAWVV0@192.168.1.29:554/live/ch0

"""

import cv2
import sys
#from PyQt5.QtWidgets import  QWidget, QLabel, QApplication
#from PyQt5.QtCore import QThread, Qt, pyqtSignal, pyqtSlot
#from PyQt5.QtGui import QImage, QPixmap

from PySide6.QtWidgets import  QWidget, QLabel, QApplication, QFrame, QGridLayout, QLineEdit, QPushButton, QVBoxLayout, QHBoxLayout
from PySide6.QtCore import QThread, Qt, Signal, Slot,QRegularExpression
from PySide6.QtGui import QImage, QPixmap
pyqtSignal = Signal
pyqtSlot = Slot
QRegExp=QRegularExpression

class Thread(QThread):
	changePixmap = pyqtSignal(QImage)

	def __init__(self,parent):
		super().__init__(parent)
		self.source=0
		self.isRunning=False
		
	def run(self):
		self.isRunning=True
		self.cap = cv2.VideoCapture(self.source)
		while self.isRunning and self.cap.isOpened():
			try:
				ret, frame = self.cap.read()
			except:
				print("streaming closed while reading")
			if ret:
				# https://stackoverflow.com/a/55468544/6622587
				rgbImage = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
				h, w, ch = rgbImage.shape
				bytesPerLine = ch * w
				convertToQtFormat = QImage(rgbImage.data, w, h, bytesPerLine, QImage.Format_RGB888)
				p = convertToQtFormat.scaled(640, 480, Qt.KeepAspectRatio)
				self.changePixmap.emit(p)
			else:
				pass #print("no new frame")
		print("release cap")
		self.cap.release()
		#cv2.destroyAllWindows()	
			
	def stop(self):
		if self.isRunning:
			self.isRunning=False
			print("release cap")
			#self.cap.release() #release before quit thread
			#cv2.destroyAllWindows()	
			self.quit()
			self.terminate()
			
"""
class VideoContainer(QWidget):
	def __init__(self):
		super().__init__()
		self.title = 'PySide Video'
		self.left = 100
		self.top = 100
		self.fwidth = 640
		self.fheight = 480
		self.initUI()

	@pyqtSlot(QImage)
	def setImage(self, image):
		#update image	
		self.label.setPixmap(QPixmap.fromImage(image)) 
	
	def initUI(self):
		self.setWindowTitle(self.title)
		self.setGeometry(self.left, self.top, self.fwidth, self.fheight)
		self.resize(1200, 800)
		
		# create a label
		self.label = QLabel(self)		
		self.label.resize(640, 480)
		self.th = Thread(self)
		self.th.changePixmap.connect(self.setImage)
		self.th.start()
		self.show()
	"""			

class VideoWidget(QWidget):
	def __init__(self):
		super().__init__()
		self.title = 'PySide Video'
		self.left = 100
		self.top = 100
		self.fwidth = 640
		self.fheight = 480
		self.padding = 10
		self.initUI()

	@pyqtSlot(QImage)
	def setImage(self, image):
		#resize image with window and center
		imWidth=self.width()-2*self.padding
		imHeight=self.height()-2*self.padding
		image = image.scaled(imWidth, imHeight, Qt.KeepAspectRatio) # remove Qt.KeepAspectRatio if not needed
		self.label.resize(image.width(), image.height()) #(640, 480)
		self.label.move((self.width()-image.width())/2, (self.height()-image.height())/2)
			
		#update image	
		self.label.setPixmap(QPixmap.fromImage(image)) 
		
	def initUI(self):
		self.setWindowTitle(self.title)
		self.setGeometry(self.left, self.top, self.fwidth, self.fheight)
		self.resize(1200, 800)
		
		# create a label
		self.label = QLabel(self)		
		self.label.resize(self.width()-2*self.padding,self.height()-2*self.padding) #(640, 480)
		self.th = Thread(self)
		self.th.changePixmap.connect(self.setImage)
		self.th.start()
		#self.show()

class VideoInterface(QFrame):
	   
	def __init__(self,parent=None):
		super(VideoInterface,self).__init__(parent)
		self.title = 'PySide Video'
		self.left = 100
		self.top = 100
		self.fwidth = 640
		self.fheight = 480
		self.padding = 10
		
		self.setWindowTitle(self.title)
		self.setGeometry(self.left, self.top, self.fwidth, self.fheight)
		#self.resize(1200, 800)
		
		self.grid=QGridLayout()
		self.setLayout(self.grid)
	   
		self.defineWidgets()
   
	def defineWidgets(self):
		#video thread
		self.model=Thread(self)
		self.model.changePixmap.connect(self.setImage)
		
		#label
		self.selectlbl = QLabel("Source:")
		self.typeBox = QLineEdit("0")
	   
		#btn
		self.button = QPushButton("Connect")
		self.button.clicked.connect(self.connec)
		
		# create a label
		self.label = QLabel(self)	
		self.label.setScaledContents(True)
		self.label.resize(640, 480)	
		#self.label.resize(self.width()-2*self.padding,self.height()-2*self.padding) #(640, 480)

		   
		#row, column[, rowSpan=1[, columnSpan=1[
		self.grid.addWidget(self.selectlbl,0,0,1,1)
		self.grid.addWidget(self.typeBox,0,1,1,2)
		self.grid.addWidget(self.button,0,4,1,1)
		self.grid.addWidget(self.label,1,0,4,5)
		


	@pyqtSlot(QImage)
	def setImage(self, image):
		#resize image with window and center
		osW=self.width()-self.label.width()
		osH=self.height()-self.label.height()
		imWidth=self.width()-osW#-22#self.width()#-2*self.padding
		imHeight=self.height()-osH#-52#self.height()#-2*self.padding
		#print("label {}x{}".format(self.label.width(), self.label.height()))
		#print("widget {}x{}".format(self.width(), self.height()))
		#image = image.scaled(imWidth, imHeight, Qt.KeepAspectRatio, Qt.SmoothTransformation) # remove Qt.KeepAspectRatio if not needed
		#image = image.scaled(self.label.size(), Qt.KeepAspectRatio, Qt.SmoothTransformation)
		#self.label.resize(image.width(), image.height()) #(640, 480)
		#self.label.move((self.width()-image.width())/2, (self.height()-image.height())/2)
			
		#update image	
		self.label.setPixmap(QPixmap.fromImage(image)) 
				
	def connec(self):
		
		if True:#self.model is None:
			if self.button.text() == "Connect":
				self.button.setText("Stop")
				self.model.stop()
				try:
					self.model.source=int(self.typeBox.text())
				except:
					self.model.source=self.typeBox.text()
				print(self.model.source)	
				self.model.start()
			else:
				self.button.setText("Connect")
				self.model.stop()#self.model.wait()

	def stop(self):
		self.model.stop()	
				


class VideoContainer(QFrame):
	debugSignal=pyqtSignal(str) #define debug signal   
	def __init__(self,parent=None):
		super(VideoContainer,self).__init__(parent)
		self.title = 'Video Container'
		self.desc = "Display video from several sources"

		
		self.setWindowTitle(self.title)

		self.resize(1200, 800)
		
		self.layout=QVBoxLayout()#QGridLayout()
		self.setLayout(self.layout)
		
		self.container=[]
	   
		self.defineWidgets()
   
	def defineWidgets(self):
		self.btnlay=QHBoxLayout()
		#btn
		self.pbutton = QPushButton("+")
		self.pbutton.clicked.connect(self.addContainer)
		self.mbutton = QPushButton("-")
		self.mbutton.clicked.connect(self.rmContainer)
		   
		
		self.btnlay.addWidget(self.pbutton)
		self.btnlay.addWidget(self.mbutton)
		self.layout.addLayout(self.btnlay)
		#self.grid.addWidget(self.button,0,4,1,1)
		
		self.grid=QGridLayout()
		self.layout.addLayout(self.grid)
		
		

		
	def addContainer(self):
		if len(self.container)<9:
			self.container.append(VideoInterface())
			self.deleteItemsOfLayout()
			self.addItemsToLayout()
			
		else:
			print("no room left")
		
	def rmContainer(self):
		if len(self.container)>0:
			self.container.pop(-1)
			self.deleteItemsOfLayout()
			self.addItemsToLayout()	
		
	def deleteItemsOfLayout(self):
		if self.grid is not None:
			while self.grid.count():
				item = self.grid.takeAt(0)
				widget = item.widget()
				if widget is not None:
					widget.setParent(None)
				else:
					deleteItemsOfLayout(item.layout())		

	def addItemsToLayout(self):
		for i,c in enumerate(self.container):
			#row, column[, rowSpan=1[, columnSpan=1[
			if i<3:
				row=0
			elif i<6:
				row=1
			else:
				row=2
			self.grid.addWidget(c,row,i-3*row,1,1)
			
	def stop(self):
		for vc in self.container:
			vc.stop()
		cv2.destroyAllWindows()	
		
	def debug(self,msg):
		sender = self.sender()
		self.debugSignal.emit(sender.__class__.__name__+" : "+msg)
			
			
						
# test widget
import signal #close signal with Ctrl+C
signal.signal(signal.SIGINT, signal.SIG_DFL)

if __name__ == '__main__':
	
		app = QApplication(sys.argv)
		#ex = VideoWidget()
		#ex=VideoInterface()
		ex=VideoContainer()
		ex.show()
		#app.aboutToQuit.connect(ex.model.stop) #stop qthread when closing window
		
		sys.exit(app.exec())
		
		

