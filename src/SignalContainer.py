#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Created on Thu Nov 17 16:59:13 2022

@author: X.Wiedmer

AC windows
Define Signal container widget that can read data sent by QThread

pip install opencv
pip install PySide6
pip install numpy
pip install pyqtgraph
"""

import cv2
import sys
import os
#from PyQt5.QtWidgets import  QMainWindow, QWidget, QLabel, QApplication
#from PyQt5.QtCore import QThread, Qt, pyqtSignal, pyqtSlot
#from PyQt5.QtGui import QImage, QPixmap

from pyqtgraph import PlotWidget, mkPen

from PySide6.QtWidgets import  QMainWindow, QWidget, QLabel, QApplication, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton, QCheckBox, QScrollArea, QSplitter
from PySide6.QtCore import QThread, Qt, Signal, Slot, QTimer
from PySide6.QtGui import QImage, QPixmap
pyqtSignal = Signal #convert pyqt to pyside
pyqtSlot = Slot

import numpy as np
import time, datetime

##########################################################################################
# simul
##########################################################################################	
class Thread(QThread):
	changeData = pyqtSignal(float,list)
	
	def __init__(self,parent,nbsignal=1):
		super(Thread,self).__init__(parent)
		self.nbsignal=nbsignal
		self.amp=[]
		self.freq=[]
		self.sign=[]
		for i in range(self.nbsignal):
			self.sign.append(np.random.choice([-1, 1]))
			self.amp.append(np.random.rand()*2)
			self.freq.append(np.random.rand()*1)
		
		self.samp=0.02
		self.time = 0
		self.data = []#[0]*3

	def run(self):
		self.isRunning=True
		
		
		while self.isRunning:
			self.time+=self.samp
			#self.data=self.amp*np.sin(2. * np.pi * self.freq *self.time)
			#self.data[0]=self.amp*np.sin(2. * np.pi * self.freq *self.time)
			#self.data[1]=self.amp*np.sin(2. * np.pi * (-0.5)*self.freq *self.time)
			#self.data[2]=self.amp*0.2*np.sin(2. * np.pi * (-0.5)*self.freq *self.time)
			self.data=[]
			for i in range(self.nbsignal):
				self.data.append(self.sign[i]*self.amp[i]*np.sin(2. * np.pi * self.freq[i] *self.time))#sign*amp*np.sin(2. * np.pi * freq *self.time)			
			
			self.changeData.emit(self.time,self.data)
			time.sleep(0.1)
					
	def stop(self):
		self.isRunning=False
		self.quit()
		self.terminate()
	
	@pyqtSlot(dict)
	def setParam(self,param):
		self.amp=param["amp"]
		self.freq=param["freq"]
		self.samp=max(0.0001,param["samp"])

##########################################################################################
# savers
##########################################################################################	
DATE_FMT = "%Y_%m_%d_%H_%M_%S"
class CSVWriter():
	def __init__(self,filename="dummy",filepath="./data"):
		self.filename=filename
		self.filepath=filepath
		self.saving=False
	
	def save(self):
		datestr = datetime.datetime.now().strftime(DATE_FMT)
		self.filename+="_"+datestr+".csv"
		self.saving=True

	@pyqtSlot(float,list)		
	def saveData(self,t,datalist):
		#txt="time\t"
		#for i in range(len(datalist)) : txt+="signal"+str(i)+"\t"
		if self.saving:
			if not os.path.exists(self.filepath):
				os.makedirs(self.filepath)
			txt="{}\t".format(t)
			for i,d in enumerate(datalist) : 
				txt+="{}\t".format(d)
			txt+="\n"
			with open(self.filepath+"/"+self.filename, 'a+') as f:
				f.write(txt)

	def stop(self):
		self.saving=False

class FileSaver(QWidget):
	def __init__(self,filename="dummy",filepath="./data"):
		super().__init__()
		self.filename=filename
		self.filepath=filepath
		self.saving=False
		self.initUI()
		
	def initUI(self):
		self.setWindowTitle("FileSaver")
		#self.resize(300, 50)
		self.setMaximumHeight(40)
		layout = QHBoxLayout()
		self.setLayout(layout)
		#create label
		self.selectlbl = QLabel("Filename:")
		layout.addWidget(self.selectlbl)
		self.lineEdit = QLineEdit("dummy")
		layout.addWidget(self.lineEdit)
		
		# create widget
		self.button = QPushButton("Save")
		self.button.clicked.connect(self.save)
		layout.addWidget(self.button)
		self.button.setEnabled(False)
		
	def setEnabled(self, status):
		
		if status == False:
			self.stop()
		self.button.setEnabled(status)
		
	def save(self):
		if self.button.text() == "Save":
			self.button.setText("Stop")
			datestr = datetime.datetime.now().strftime(DATE_FMT)
			self.filename=self.lineEdit.text()
			self.filename+="_"+datestr
			self.saving=True
			print(self.filepath)
		else:
			self.stop()
			
	@pyqtSlot(float,list)		
	def saveData(self,t,datalist):
		#txt="time\t"
		#for i in range(len(datalist)) : txt+="signal"+str(i)+"\t"
		if len(datalist)==0:
			self.stop()
		if self.saving:
			print(self.filepath+"/"+self.filename)
			if not os.path.exists(self.filepath):
				os.makedirs(self.filepath)
			txt="{}\t".format(t)
			for i,d in enumerate(datalist) : 
				txt+="{}\t".format(d)
			txt+="\n"
			with open(self.filepath+"/"+self.filename, 'a+') as f:
				
				f.write(txt)

	def stop(self):
		self.button.setText("Save")
		self.saving=False	
					
##########################################################################################
# List containers
##########################################################################################		
		
class ListContainer(QScrollArea):
	changeItem=pyqtSignal(list)
	def __init__(self,items=None, parent=None):
		super(ListContainer, self).__init__(parent)
		self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
		self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
		self.setWidgetResizable(True)
		self.listItem=items
		
		
		if self.listItem==None:
			self.listItem=[0]*50
		
		
		container=QWidget()
		self.setWidget(container)
		self.layout = QVBoxLayout(container)
		self.initUI()
		
	def initUI(self):
		self.itemChk=[]
		self.listState=[False]*len(self.listItem)
		for i,s in enumerate(self.listItem):
			self.itemChk.append(QCheckBox("Signal"+str(i)))
			self.itemChk[i].setChecked(False)
			self.itemChk[i].stateChanged.connect(self.changeChk)
			self.layout.addWidget(self.itemChk[i])
	
	def changeChk(self,state):
		
		for i,s in enumerate(self.itemChk):
			if s.text() == self.sender().text():
				#print("{} : {}".format(self.sender().text(),s.text()))
				self.listState[i]=True if state>0 else False
		self.changeItem.emit(self.listState)
	
	def setList(self,items):
		self.listItem=items
		self.listState=[False]*len(self.listItem)
		
		for i in reversed(range(self.layout.count())): 
			self.layout.itemAt(i).widget().stateChanged.disconnect()
			self.layout.itemAt(i).widget().setParent(None)		
		self.initUI()



class SignalList(QScrollArea):
	changeItem=pyqtSignal(list)
	#changeData=pyqtSignal(float,float)#[pyqtSignal(float,float) for i in range(20)]
	
	
	def __init__(self,items=None, parent=None):
		super(SignalList, self).__init__(parent)
		self.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
		self.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOn)
		self.setWidgetResizable(True)
		self.listItem=items
		
		self.timer = QTimer()
		self.timer.setInterval(100)
		self.timer.timeout.connect(self.updateUI)
		self.timer.start()
		
		
		if self.listItem==None:
			self.listItem=[0]*3
		
		container=QWidget()
		self.setWidget(container)
		self.layout = QVBoxLayout(container)
		self.initUI()
		
	def initUI(self):
		self.items=[]
		self.listState=[False]*len(self.listItem)
		for i,s in enumerate(self.listItem):
			self.items.append(SignalContainer("Signal"+str(i)))
			self.layout.addWidget(self.items[i])
			self.items[i].hide()
			#self.changeData.connect(partial(self.items[i].setData,i))
			#self.paramEdit[findex].textModified.connect(partial(self.setParam,k))
			
			
	def updateUI(self):
		workers=[]
		for i,s in enumerate(self.items):
			self.items[i].updateUI()
			#self.items[i].worker=Worker(self.items[i].updateUI) #nok
			#self.threadpool.start(self.items[i].worker)
				
	@pyqtSlot(float,list)
	def setData(self,t,dataList):
		for i,s in enumerate(self.items):
			if i<len(dataList):
				s.updateData.emit(t,dataList[i])
				#s.setData(t,dataList[i]) #NOK freeze
				
	def setList(self,items):
		self.listItem=items
		self.listState=[False]*len(self.listItem)
		
		for i in reversed(range(self.layout.count())): 
			#self.layout.itemAt(i).widget().stateChanged.disconnect()
			self.layout.itemAt(i).widget().setParent(None)      
		self.initUI()   
	
	def changeDisp(self,states):
		for i,s in enumerate(states):
			self.items[i].setHidden(not s)
		
	def stop(self):
		self.model.stop()   
##########################################################################################
# Widgetcontainers
##########################################################################################		


class SignalContainer(QWidget):
	updateData=pyqtSignal(float,float)
	
	def __init__(self,title='Signal',index=0):
		super().__init__()
		self.title = title
		self.name = title
		self.time = []
		self.data = []
		self.maxpoint=65535
		self.index=0
		
		self.symbol = np.random.choice([None,'+','o','x'])
		r=np.random.randint(255) #random color
		g=np.random.randint(255)
		b=np.random.randint(255)
		self.pen = mkPen(color=(r, g, b), width=3, style=Qt.DashLine)   #line style
		self.updateData.connect(self.setData)
		
		#self.timer = QTimer()
		#self.timer.setInterval(100)
		#self.timer.timeout.connect(self.updateUI)
		#self.timer.start()
			
		self.initUI()
		
	@pyqtSlot(float,float)
	def setData(self, t,d):
		if type(d) is list: d=d[self.index]
		#append data
		self.time.append(t)
		self.data.append(d)
		#remove first item
		if len(self.data)>self.maxpoint:
			self.time.pop(0)
			self.data.pop(0)
			
	def updateUI(self): 
		#update graph
		self.graphWidget.clear()
		self.graphWidget.plot(self.time, self.data,name = self.name,pen=self.pen,symbol=self.symbol, symbolSize=5, symbolBrush='w')
		self.graphWidget.setXRange(self.time[-1]-10, self.time[-1], padding=0)
		self.graphWidget.setYRange(min(-2,min(self.data)), max(2,max(self.data)), padding=0.1)

	def initUI(self):
		self.setWindowTitle(self.title)
		self.resize(800, 400)
		self.setMinimumHeight(200)
		layout = QVBoxLayout()
		self.setLayout(layout)
		
		# create widget
		self.graphWidget = PlotWidget()
		layout.addWidget(self.graphWidget)
		
		#tune plots
		
		self.graphWidget.setBackground((50,50,50,220))   # RGBA         #background
		self.graphWidget.setTitle("{}(t)".format(self.name), color="w", size="20pt")    #add title
		styles = {'color':'r', 'font-size':'20px'}                      #add label style
		self.graphWidget.setLabel('left', '{} [SI]'.format(self.name), **styles)            #add ylabel
		self.graphWidget.setLabel('bottom', 'time [s]', **styles)           #add xlabel
		self.graphWidget.showGrid(x=True, y=True)                       #add grid
		self.graphWidget.addLegend()                                    #add grid
		
		self.graphWidget.setYRange(-2, 2, padding=0.1)
		
		#plot data
		self.graphWidget.plot(self.time, self.data,name = "signal",pen=self.pen,symbol='+', symbolSize=5, symbolBrush='w')
		
		#manage thread
		#self.th = Thread(self)
		#self.th.changeData.connect(self.setData)
		#self.th.start()
		
	def stop(self):
		self.th.stop()
		
		
class SignalsContainerV0(QWidget):
	changeParam = pyqtSignal(dict)
	
	def __init__(self):
		super().__init__()
		self.title = 'Signal'
		self.span=20
		self.nbpoint=100
		self.time = []#[0]*self.nbpoint
		self.data = []#[[0]*self.nbpoint]*20#[[0]*1000,[0]*1000,[0]*1000]
		self.pen=[]
		
		self.time = np.linspace(0,1, 1000)*10
		for i,d in enumerate(self.data):
			x = np.random.choice([-1, 1]) #random sign
			s = np.random.rand()*0.2 #random scale
			fun=np.random.choice([np.sin, np.cos]) #random function
			self.data[i]=x*fun(self.time) + np.random.normal(scale=s, size=len(self.time))
			r=np.random.randint(255) #random color
			g=np.random.randint(255)
			b=np.random.randint(255)
			style = np.random.choice([Qt.DashLine, Qt.SolidLine, Qt.DotLine, Qt.DashDotLine])
			symbol = np.random.choice(['','+','o','x'])
			
			
			self.pen.append(mkPen(color=(r, g, b), width=3, style=Qt.DashLine))	#line style

		self.sigstate=[False,False,False]
		self.initUI()
		
	@pyqtSlot(float,list)
	def setData(self, t,dataList):
		
		#check number of signals
		if(len(self.data)!=len(dataList)):
			self.select.setList(["signal{}".format(i) for i in range(len(dataList))])
			self.sigstate=[False for i in range(len(dataList))]
			#self.time = np.linspace(0,1, 1000)*10
			#self.data = []#[[0]*1000,[0]*1000,[0]*1000]
			self.pen=[]
			self.time = []#[0]*self.nbpoint
			self.data = []#[[0]*self.nbpoint]*len(dataList)
			for i in range(len(dataList)):
				self.data.append([])
				#self.data.append(np.zeros(1000))
				r=np.random.randint(255) #random color
				g=np.random.randint(255)
				b=np.random.randint(255)
				self.pen.append(mkPen(color=(r, g, b), width=3, style=Qt.DashLine))	#line style
		
		try:
			self.time.append(t) #append data
			#self.time.pop(0) #remove first item
		except:
			np.append(self.time,float(t))
			#self.time=self.time[1:]
		
		#self.data.append(d)	
		#self.data.pop(0)
		
		
		#update graph
		self.graphWidget.clear()
		#self.graphWidget.plot(self.time, self.data,name = "signal",pen=self.pen,symbol='+', symbolSize=5, symbolBrush='w')
		for i,data in enumerate(dataList):
			try:			
				self.data[i].append(data)
				#self.data[i].pop(0) #remove first point
			except:
				np.append(self.data[i],data)
				#self.data[i]=self.data[i][1:] #remove first point
				
			if self.sigstate[i]: #display signal
				self.graphWidget.plot(self.time, self.data[i],name = "signal"+str(i),pen=self.pen[i])
		if self.time[-1]>self.span:
			self.graphWidget.setXRange(self.time[-1]-self.span, self.time[-1], padding=0)
		else:
			self.graphWidget.setXRange(0, self.span, padding=0)
		#self.graphWidget.setYRange(min(-2,min(self.data)), max(2,max(self.data)), padding=0.1)

	def initUI(self):
		self.setWindowTitle(self.title)
		self.resize(800, 400)
		self.mainLayout = QHBoxLayout()
		self.setLayout(self.mainLayout)
		self.splitter=QSplitter()
		self.mainLayout.addWidget(self.splitter)
		
		self.select=ListContainer(["signal{}".format(i) for i in range(len(self.data))])
		self.select.changeItem.connect(self.setSignal)
		#self.mainLayout.addWidget(self.select)
		self.splitter.addWidget(self.select)
		
		self.signalLayout=QVBoxLayout()
		#create param
		self.amplbl = QLabel("Ampl")
		self.amp=QLineEdit("2")
		self.amp.returnPressed.connect(self.setParam)
		
		self.freqlbl = QLabel("Freq")
		self.freq=QLineEdit("1")
		self.freq.returnPressed.connect(self.setParam)
		
		self.samplbl = QLabel("Ts")
		self.samp=QLineEdit("0.02")
		self.samp.returnPressed.connect(self.setParam)
		
		self.conf = QPushButton("Configure")
		self.conf.clicked.connect(self.setParam)
		
		paramlayo = QHBoxLayout()
		paramlayo.addWidget(self.amplbl)
		paramlayo.addWidget(self.amp)
		paramlayo.addWidget(self.freqlbl)
		paramlayo.addWidget(self.freq)
		paramlayo.addWidget(self.samplbl)
		paramlayo.addWidget(self.samp)
		paramlayo.addWidget(self.conf)
		#self.signalLayout.addLayout(paramlayo)
		
		# create widget
		self.graphWidget = PlotWidget()
		self.signalLayout.addWidget(self.graphWidget)
		#self.mainLayout.addLayout(self.signalLayout)
		self.splitter.addWidget(self.graphWidget)
        
        #tune plots
		self.graphWidget.setBackground((50,50,50,220))   # RGBA 		#background
		self.graphWidget.setTitle("Signal(t)", color="w", size="20pt")	#add title
		styles = {'color':'r', 'font-size':'20px'}						#add label style
		self.graphWidget.setLabel('left', 'signal [SI]', **styles)			#add ylabel
		self.graphWidget.setLabel('bottom', 'time [s]', **styles)			#add xlabel
		self.graphWidget.showGrid(x=True, y=True)						#add grid
		self.graphWidget.addLegend()									#add grid
		self.graphWidget.setXRange(0, self.span, padding=0)
		self.graphWidget.setYRange(-2, 2, padding=0.1)
        
        #plot data
		#self.graphWidget.plot(self.time, self.data[0],name = "signal",pen=self.pen,symbol='+', symbolSize=5, symbolBrush='w')
		
		#manage thread
		#self.th = Thread(self)
		#self.amp.setText(str(self.th.amp))
		#self.freq.setText(str(self.th.freq))
		#self.samp.setText(str(self.th.samp))
		#self.th.changeData.connect(self.setData) #reception
		#self.changeParam.connect(self.th.setParam) #emission
		#self.th.start()
		
	def setParam(self):
		if self.amp.text()!='' and self.freq.text()!=''  and self.samp.text()!='':
			if float(self.samp.text())>0:
				d={"amp":float(self.amp.text()),"freq":float(self.freq.text()),"samp":float(self.samp.text())}
				self.changeParam.emit(d)
	
	@pyqtSlot(list)			
	def setSignal(self,states):
		#print(states)
		self.sigstate=states
		
		#update graph
		self.graphWidget.clear()
		#self.graphWidget.plot(self.time, self.data,name = "signal",pen=self.pen,symbol='+', symbolSize=5, symbolBrush='w')
		for i,data in enumerate(self.data):
			if self.sigstate[i]: #display signal
				self.graphWidget.plot(self.time, self.data[i],name = "signal"+str(i),pen=self.pen[i])

class SignalsContainer(QWidget):
	def __init__(self):
		super().__init__()	
		self.title = 'SignalsContainer'
		self.signals=[]#[0,0,0]
		self.sigstate=[] #[False,False,False]
		self.initUI()
	
	def initUI(self):
		#define main window
		self.setWindowTitle(self.title)
		self.resize(800, 400)
		self.mainLayout = QHBoxLayout()
		self.setLayout(self.mainLayout)
		
		#define splitter
		self.splitter=QSplitter()
		self.mainLayout.addWidget(self.splitter)
		self.select=ListContainer(["signal{}".format(i) for i in range(len(self.signals))])
		self.select.changeItem.connect(self.setSignal)
		self.splitter.addWidget(self.select)
		self.splitter.setStretchFactor(0,1)
		
		
		self.container=SignalList(["signal{}".format(i) for i in range(len(self.signals))])
		self.splitter.addWidget(self.container)
		self.splitter.setStretchFactor(1,3)
		
		self.model = None

	@pyqtSlot(list)			
	def setSignal(self,states):
		self.sigstate=states
		self.container.changeDisp(self.sigstate)
	
	def setData(self,t,dataList):
		
		if len(self.signals)!=len(dataList):
			self.signals=dataList
			self.select.setList(["signal{}".format(i) for i in range(len(self.signals))])
			self.sigstate=self.select.listState
			self.container.setList(["signal{}".format(i) for i in range(len(self.signals))])
			
		#newList=[d for i,d in enumerate(dataList) if self.sigstate[i] is True]
		
		self.container.setData(t,dataList)
					
	def stop(self):
		self.model.stop()	
			
import signal #close signal with Ctrl+C
signal.signal(signal.SIGINT, signal.SIG_DFL)
if __name__ == '__main__':
		app = QApplication(sys.argv)
		ex = SignalsContainer()
		#manage thread
		ex.model = Thread(ex,3)
		#ex.amp.setText(str(ex.th.amp))
		#ex.freq.setText(str(ex.th.freq))
		#ex.samp.setText(str(ex.th.samp))
		ex.model.changeData.connect(ex.setData) #reception
		#ex.changeParam.connect(ex.model.setParam) #emission
		ex.model.start()
		ex.show()
		app.aboutToQuit.connect(ex.stop) #stop qthread when closing window
		
		sys.exit(app.exec())
	
		

