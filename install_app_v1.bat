python -m PyInstaller --noconfirm --log-level=WARN ^
    --onefile --noconsole ^
    --hidden-import=PySide2 ^
    --hidden-import=shiboken2 ^
	--hidden-import=pyqtgraph ^
    --add-data  ./resources;resources ^
	--add-data  ./src;src ^
    --icon=./resources/logo_araignee.ico ^
    ACMonitor.py

    
