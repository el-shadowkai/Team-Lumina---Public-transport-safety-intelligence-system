import sys
import time
import urllib.request
from PyQt5.QtCore import QUrl, Qt
from PyQt5.QtWidgets import QApplication, QMainWindow
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtGui import QIcon

class PassengerMobileApp(QMainWindow):
    def __init__(self, url):
        super().__init__()
        self.setWindowTitle("SafeSphere Mobile App")
        
        # Make the window look like a modern mobile phone
        self.setFixedSize(400, 850)
        
        # Setting a nice stylesheet and background
        self.setStyleSheet("""
            QMainWindow {
                background-color: #0b0f19;
            }
        """)

        # Add WebBrowser Widget
        self.browser = QWebEngineView()
        self.browser.setUrl(QUrl(url))
        
        # Remove standard scrollbars to look more native
        self.browser.page().setBackgroundColor(Qt.transparent)
        
        self.setCentralWidget(self.browser)

def check_streamlit_running(url, retries=10):
    """Wait for the Streamlit app to start up before locking the UI."""
    print(f"Waiting for passenger app to launch at {url} ...")
    for _ in range(retries):
        try:
            response = urllib.request.urlopen(url)
            if response.getcode() == 200:
                print("App is online!")
                return True
        except Exception:
            time.sleep(1)
    return False

if __name__ == "__main__":
    app_url = "http://localhost:8502/"  # The default port for the second streamlit instance
    
    # Check if streamlit is up (give it a few seconds)
    if not check_streamlit_running(app_url):
        print("Warning: Passenger App is not detected on port 8502.")
        print("Continuing anyway... You might see a 'Site cannot be reached' error temporarily.")

    # Create and run the native desktop window
    app = QApplication(sys.argv)
    
    window = PassengerMobileApp(app_url)
    window.show()
    
    sys.exit(app.exec_())
