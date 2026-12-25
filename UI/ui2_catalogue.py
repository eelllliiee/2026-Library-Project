
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel, 
    QLineEdit, 
    QTableWidget, 
    QHeaderView, 
    QTableWidgetItem, 
    QHBoxLayout, 
    QButtonGroup, 
    QPushButton, 
    QDateEdit, 
)

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import database

from PySide6.QtCore import QDate, Qt

from datetime import datetime

class DateTableWidgetItem(QTableWidgetItem): # to handle dates 
    def __lt__(self, other):
        date1 = self.data(Qt.UserRole)
        date2 = other.data(Qt.UserRole)
        return date1 < date2


class CatalogueTab(QWidget): # make the catalogue panel 

    def __init__(self):
        super().__init__()

        self.books = []

        self.load_books()

        self.selected_shelves = set() # currently selected 
        self.shelf_button_list = []
        self.setup_catalogue()  # fill with contents of tab 

    def setup_catalogue(self): # define contents 

        layout = QVBoxLayout(self)  # make a box 

        title = QLabel("Library Catalogue") # make title word
        title.setObjectName("pageTitle") # make title 
        layout.addWidget(title) # place title 

        # search option -----

        self.search = QLineEdit() # search option 
        self.search.setPlaceholderText("Search by author or name...") # text suggestion 
        self.search.textChanged.connect(self.filter_books) # connext search ability to part in ui 
        layout.addWidget(self.search) # add to ui 

        self.table = QTableWidget() # make table to display catalogue 
        self.table.setColumnCount(5) # it has 4 columns 

        self.table.setAlternatingRowColors(True)

        self.count_label = QLabel()
        self.count_label.setObjectName("countLabel")
        layout.addWidget(self.count_label)

        # date search ------

        date_layout = QHBoxLayout() # box 

        date_layout.addWidget(QLabel("From:"))
        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDisplayFormat("dd-MM-yyyy")
        self.start_date.setDate(QDate(2026, 12, 25))
        date_layout.addWidget(self.start_date) # starting date 

        date_layout.addWidget(QLabel("To:"))
        self.end_date = QDateEdit()
        self.end_date.setCalendarPopup(True)
        self.end_date.setDisplayFormat("dd-MM-yyyy")
        self.end_date.setDate(QDate.currentDate())
        date_layout.addWidget(self.end_date) # end date is today 

        self.start_date.dateChanged.connect(self.filter_books)
        self.end_date.dateChanged.connect(self.filter_books)
        layout.addLayout(date_layout)

        # shelves filter ----- 

        shelf_heading = QLabel("Choose the shelves") # what i call the option 
        shelf_heading.setObjectName("sectionTitle") 
        layout.addWidget(shelf_heading)

        self.shelf_layout = QHBoxLayout() # layout 

        self.shelf_buttons = QButtonGroup(self) # make buttons
        self.shelf_buttons.setExclusive(False) # we can click multiple at the same time 

        # fetch the names of all the shelves 
       

        layout.addLayout(self.shelf_layout) # add to ui 


        # put in books -----

        self.table.setHorizontalHeaderLabels([ # column headers 
            "Author", "Name", "Type", "Shelf", "Date added"
        ])
        self.table.horizontalHeader().setSectionResizeMode( # stretch to fill page width 
            QHeaderView.Stretch
        )
        self.table.setSortingEnabled(True) # we may sort 
        layout.addWidget(self.table) # add to ui 
        self.populate_table(self.books) # fill table with books we have defined earlier 

    def load_books(self):

        books = database.get_books()
        self.books = []

        for book in books:
            self.books.append({
                "id": book["id"],
                "author": book["author"],
                "name": book["title"],
                "type": book["type"],
                "shelf": book["shelf"] or "",
                "date": book["date_added"]
            })

    def refresh_shelf_buttons(self):

        # remove old buttons
        while self.shelf_layout.count():
            item = self.shelf_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        # reset button group
        self.shelf_buttons = QButtonGroup(self)
        self.shelf_buttons.setExclusive(False)
        self.shelf_button_list = []
        # get actual shelves from database
        shelves = database.get_shelves()
        # keep only selections that still exist
        shelf_names = {shelf["name"] for shelf in shelves}
        self.selected_shelves.intersection_update(shelf_names)

        # create updated buttons
        for shelf in shelves:
            shelf_name = shelf["name"]
            self.create_shelf_button(shelf_name)
            button = self.shelf_button_list[-1]
            if shelf_name in self.selected_shelves:
                button.setChecked(True)

    def refresh_catalogue(self):
        self.load_books()
        self.refresh_shelf_buttons()
        self.filter_books(self.search.text())

    def populate_table(self, books): # how we fill the table with our books 

        self.table.setSortingEnabled(False) # disable sort option while we fill
 
        self.table.setRowCount(len(books)) # how many books 

        for row, book in enumerate(books): # for each book 
            values = [ # associated values
                book["author"],
                book["name"],
                book["type"],
                book["shelf"], 
                book["date"]
            ]
            for col, value in enumerate(values): # for each of these values 
                if col == 4:
                    item = DateTableWidgetItem(value)
                else:
                    item = QTableWidgetItem(value)

                if col == 4: # if date get date from string 
                    date_value = datetime.strptime(value, "%Y-%m-%d")
                    item.setData(
                        Qt.UserRole,
                        date_value.timestamp()
                    )
                self.table.setItem(row, col, item)

        self.table.setSortingEnabled(True) # now allow sorting 

        self.count_label.setText(
            f"{len(books)} books found"
        )

    def create_shelf_button(self, shelf):

        button = QPushButton(shelf)
        button.setCheckable(True)

        self.shelf_layout.addWidget(button)
        self.shelf_buttons.addButton(button)

        # store button and its shelf name
        button.clicked.connect(
            lambda checked, s=shelf: self.select_shelf(s, checked)
        )

        # Keep references to buttons
        self.shelf_button_list.append(button)

    def select_shelf(self, shelf, checked):
        if checked:
            self.selected_shelves.add(shelf)
        else:
            self.selected_shelves.discard(shelf)
        self.filter_books(text = "")

    def filter_books(self, text): # filter function 

        if text is None or not isinstance(text, str):
            text = self.search.text()

        text = text.lower() # lowercase so case doesnt matter 
        filtered = []

        start = self.start_date.date().toPython()
        end = self.end_date.date().toPython()

        for book in self.books:
            shelf_matches = ( # 1 - check shelves 
                not self.selected_shelves
                or book["shelf"] in self.selected_shelves
            )
            search_matches = (text in book["name"].lower() or text in book["author"].lower()) # 2 - check text 

            book_date = datetime.strptime(
                book["date"], "%Y-%m-%d"
            ).date()
            date_matches = (
                start <= book_date <= end
            )

            if shelf_matches and search_matches and date_matches:
                filtered.append(book)

        self.populate_table(filtered) # return only matches in table 




