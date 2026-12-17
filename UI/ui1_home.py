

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
        title_value_label = QLabel(value) # make the value label

        title_label.setObjectName("statTitle") # set the object name for styling
        title_value_label.setObjectName("statValue") # set the object name for styling

        layout.addWidget(title_label) # add the title label to the layout
        layout.addWidget(title_value_label) # add the value label to the layout

        card.setLayout(layout) 

        return card # return the card

    def add_shelf(self):

        name, accepted = QInputDialog.getText(
            self,
            "Add Shelf",
            "Enter shelf name:"
        )

        if accepted and name.strip():

            self.shelf_list.addItem(name.strip())

    def delete_shelf(self):

        selected_item = self.shelf_list.currentItem() # get shelf 

        if selected_item is None: 
            QMessageBox.warning(
                self,
                "No shelf selected",
                "Please select a shelf to delete."
            )
            return

        # Ask for confirmation
        reply = QMessageBox.question(
            self,
            "Delete shelf",
            f"Are you sure you want to delete '{selected_item.text()}'?",
            QMessageBox.Yes | QMessageBox.No
        )

        # Delete if user confirms
        if reply == QMessageBox.Yes:

            row = self.shelf_list.row(selected_item)
            self.shelf_list.takeItem(row)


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
        stats_layout.addWidget(self.create_stat_card("Shelves", "0"), 0, 0) # add the total books card
        stats_layout.addWidget(self.create_stat_card("Books", "0"), 0, 1) # add the total books card
        stats_layout.addWidget(self.create_stat_card("Books about INSERT TOPIC", "0"), 0, 2) # add the total books card

        layout.addLayout(stats_layout) # add the stats layout to the main layout

        # ----- shelves -----

        shelf_heading = QLabel("shelves")  # make label 
        shelf_heading.setObjectName("sectionTitle") # objective name 
        layout.addWidget(shelf_heading) # add that heading 

        # shelf list 
        self.shelf_list = QListWidget()
        self.shelf_list.addItems([ # example content 
            "Living Room       |       42 books",
            "Office             |       86 books",
            "Bedroom            |       35 books",
            ])

        layout.addWidget(self.shelf_list)

        # add shelf! 
        self.add_shelf_button = QPushButton("+ Add Shelf") # make the button
        layout.addWidget(self.add_shelf_button)            # add the button
        self.add_shelf_button.clicked.connect(self.add_shelf) # make button usable 

        # delet shelf! 
        self.delete_shelf_button = QPushButton("- Delete Selected Shelf") # make button
        layout.addWidget(self.delete_shelf_button) # add button
        self.delete_shelf_button.clicked.connect(self.delete_shelf) # make usable 


