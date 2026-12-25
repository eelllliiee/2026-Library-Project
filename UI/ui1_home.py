

from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QFrame,
    QPushButton,
    QGridLayout,
    QListWidget,
    QInputDialog, 
    QMessageBox
)

from PySide6.QtCore import Qt

import sys 
from pathlib import Path 

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import database


# make the main window 
# what does this part do? it actually makes the window 
class HomeTab(QWidget):

    def __init__(self):

        super().__init__()
        self.setup_home_tab() # fill in contents defined below 

    # define summary card function
    # what does this card do? it shows the number of books in the library, the number of authors, and the number of years represented in the library
    def create_stat_card(self, title, value): 

        card = QFrame() # make the card frame
        card.setObjectName("statCard") # set the object name for styling

        layout = QVBoxLayout(card) # make the layout for the card

        title_label = QLabel(title) # make the title label  
        title_value_label = QLabel(str(value)) # make the value label

        title_label.setObjectName("statTitle") # set the object name for styling
        title_value_label.setObjectName("statValue") # set the object name for styling

        layout.addWidget(title_label) # add the title label to the layout
        layout.addWidget(title_value_label) # add the value label to the layout

        card.setLayout(layout) 

        return card, title_value_label # return the card


    # define the function to set up the home tab
    # what does this function do? it sets up the home tab with a title and three summary cards
    def setup_home_tab(self):

        layout = QVBoxLayout(self) # place the layout in the home tab

        # page title 
        header_label = QLabel("Library Summary") # make the header label
        header_label.setObjectName("pageTitle") # set the object name for styling

        layout.addWidget(header_label) # add the header label to the layout

        # ----- stats cards -----

        # add stats cards 
        stats_layout = QGridLayout() # make the layout for the stats cards

        self.shelves_card, self.shelves_value = self.create_stat_card(
            "Shelves", 0
        )
        self.books_card, self.books_value = self.create_stat_card(
            "Books", 0
        )
        self.topic_card, self.topic_value = self.create_stat_card(
            "Books about INSERT TOPIC", 0
        )

        stats_layout.addWidget(self.shelves_card)
        stats_layout.addWidget(self.books_card)
        stats_layout.addWidget(self.topic_card)

        layout.addLayout(stats_layout) # add the stats layout to the main layout

        # ----- shelves -----

        shelf_heading = QLabel("shelves")  # make label 
        shelf_heading.setObjectName("sectionTitle") # objective name 
        layout.addWidget(shelf_heading) # add that heading 

        # shelf list 
        self.shelf_list = QListWidget()

        layout.addWidget(self.shelf_list)

        # add shelf! 
        self.add_shelf_button = QPushButton("+ Add Shelf") # make the button
        layout.addWidget(self.add_shelf_button)            # add the button
        self.add_shelf_button.clicked.connect(self.add_shelf) # make button usable 

        # delet shelf! 
        self.delete_shelf_button = QPushButton("- Delete Selected Shelf") # make button
        layout.addWidget(self.delete_shelf_button) # add button
        self.delete_shelf_button.clicked.connect(self.delete_shelf) # make usable 

        self.refresh_home() # adjust with table info

    def refresh_home(self):

        self.shelf_list.clear() # clear fake shelves 
        shelves = database.get_shelves() # actually fill w db content 

        for shelf in shelves: # for each shelf get book count 

            book_count = database.get_shelf_book_count(shelf["id"])
            self.shelf_list.addItem(
                f"{shelf['name']}       |       {book_count} books"
            ) # say name and number of books 

            item = self.shelf_list.item(self.shelf_list.count() - 1)
            item.setData(Qt.UserRole, shelf["id"])       

        
         
        self.shelves_value.setText(str(len(shelves)))
        self.books_value.setText(str(database.get_book_count()))

    def add_shelf(self): # add a new shelf 

        shelf_name, ok = QInputDialog.getText(
            self,
            "Add Shelf",
            "Enter shelf name:"
        ) # suggested text 

        if ok and shelf_name.strip(): # if all is well 
            try:
                database.add_shelf(shelf_name) # add shelf 
            except Exception:
                QMessageBox.warning(
                    self,
                    "Error",
                    "This shelf already exists or could not be added."
                )
            self.refresh_home()

    def delete_shelf(self):

        item = self.shelf_list.currentItem()

        if item is None: # if no shelf selected cannot delete 
            QMessageBox.warning(
                self,
                "No selection",
                "Please select a shelf first."
            )
            return

        shelf_id = item.data(Qt.UserRole)

        reply = QMessageBox.question(
            self,
            "Delete Shelf",
            "Are you sure you want to delete this shelf?\n"
            "Books on this shelf will remain in your catalogue "
            "but become unassigned.",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            database.delete_shelf(shelf_id)
            self.refresh_home()

