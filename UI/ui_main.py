

# necessary imports 
import sys
from pathlib import Path 

from PySide6.QtWidgets import (
    QApplication,
    QMainWindow,
    QTabWidget
)

from ui1_home import HomeTab
from ui2_catalogue import CatalogueTab
from ui3_newbook import NewbooksTab

#import db 
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import database

# make the main window 
# what does this part do? it actually makes the window 
class LibraryApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("My Library") # name 
        self.setMinimumSize(800, 600)     # minimum size 

        # Create a tab widget
        self.tabs = QTabWidget()          # make the tabs
        self.setCentralWidget(self.tabs)  # make the tabs the main window

        # Create tabs
        self.home_tab = HomeTab()         # make the home tab
        self.catalogue = CatalogueTab()        # make the catalogue tab
        self.add_book_tab = NewbooksTab()     # make the add book tab

        # Add tabs to the tab widget
        self.tabs.addTab(self.home_tab, "Home")         # add the home tab
        self.tabs.addTab(self.catalogue, "Catalogue")   # add the catalogue tab
        self.tabs.addTab(self.add_book_tab, "Add Book") # add the add book tab
        self.tabs.currentChanged.connect(self.refresh_tabs)

    def refresh_tabs(self, index):

        if index == 0:
            self.home_tab.refresh_home()

        if index == 1:
            self.catalogue.refresh_catalogue()

        elif index == 2:
            self.add_book_tab.load_shelves()


# launch app 
# what does this part do? it makes the app open 
if __name__ == "__main__": # if this file is run directly, then launch the app

    database.initialize_database() # make db 

    app = QApplication(sys.argv) # make the app

    window = LibraryApp() # make the main window
    window.show()         # show the main window

    with open("UI/style.qss", "r") as f:
        _style = f.read()
        app.setStyleSheet(_style)

    sys.exit(app.exec()) # run the app and exit when done


