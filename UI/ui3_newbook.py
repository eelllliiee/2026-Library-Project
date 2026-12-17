
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QFrame,
    QPushButton,
    QGridLayout,
    QListWidget,
    QInputDialog, 
    QMessageBox, 
    QHBoxLayout
)


# make the add new book window 
class NewbooksTab(QWidget):

    def __init__(self):

        super().__init__()
        self.setup_newbook_tab() # fill in contents defined below 

    def setup_newbook_tab(self):

        layout = QVBoxLayout(self) # place the layout in the tab
        
        # page title 
        header_label = QLabel("Add new books") # make the header label
        header_label.setObjectName("pageTitle") # set the object name for styling
        layout.addWidget(header_label) # add the header label to the layout

        # select shelf ----- 

        shelf_heading = QLabel("Choose a method") # what i call the option 
        shelf_heading.setObjectName("sectionTitle") 
        layout.addWidget(shelf_heading)
                        
        self.shelf_layout = QHBoxLayout() # layout 

        # add book method ----- 

        method_heading = QLabel("Choose a method") # what i call the option 
        method_heading.setObjectName("sectionTitle") 
        layout.addWidget(method_heading)
                
        self.method_layout = QHBoxLayout() # layout 

        # table of candidates 

        candidates_heading = QLabel("Choose the shelves") # what i call the option 
        candidates_heading.setObjectName("sectionTitle") 
        layout.addWidget(candidates_heading)
        
        self.candidates_layout = QHBoxLayout() # layout 


        