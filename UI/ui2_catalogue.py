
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
    QPushButton
)

class CatalogueTab(QWidget): # make the catalogue panel 

    def __init__(self):
        super().__init__()

        self.books = [ # a fake example with author name type (NA for now) shelf 
            {"author": "J.R.R. Tolkien", "name": "The Hobbit", "type": "NA", "shelf": "A1"},
            {"author": "George Orwell", "name": "1984", "type": "NA", "shelf": "A2"},
            {"author": "Frank Herbert", "name": "Dune", "type": "NA", "shelf": "B1"},
        ]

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
        self.table.setColumnCount(4) # it has 4 columns 

        self.count_label = QLabel()  # label of how many books filtered 
        layout.addWidget(self.count_label)

        # shelves filter ----- 

        shelf_heading = QLabel("Choose the shelves") # what i call the option 
        shelf_heading.setObjectName("sectionTitle") 
        layout.addWidget(shelf_heading)

        self.shelf_layout = QHBoxLayout() # layout 

        self.shelf_buttons = QButtonGroup(self) # make buttons
        self.shelf_buttons.setExclusive(False) # we can click multiple at the same time 

        # fetch the names of all the shelves 
        shelves = sorted(set(book["shelf"] for book in self.books))
        for shelf in shelves:
            self.create_shelf_button(shelf) # button for each shelf 

        layout.addLayout(self.shelf_layout) # add to ui 


        # put in books -----

        self.table.setHorizontalHeaderLabels([ # column headers 
            "Author", "Name", "Shelf", "Type"
        ])
        self.table.horizontalHeader().setSectionResizeMode( # stretch to fill page width 
            QHeaderView.Stretch
        )
        layout.addWidget(self.table) # add to ui 
        self.populate_table(self.books) # fill table with books we have defined earlier 

    def populate_table(self, books): # how we fill the table with our books 
 
        self.table.setRowCount(len(books)) # how many books 

        for row, book in enumerate(books): # for each book 
            values = [ # associated values
                book["author"],
                book["name"],
                book["type"],
                book["shelf"]
            ]
            for col, value in enumerate(values): # for each of these values 
                self.table.setItem(row, col, QTableWidgetItem(value)) # put in right row and column 

        self.count_label.setText(
            f"{len(books)} books found"
        )

    def create_shelf_button(self, shelf):

        button = QPushButton(shelf)
        button.setCheckable(True)

        button.setStyleSheet("""
            QPushButton {
                padding: 8px 16px;
                border: 1px solid #cccccc;
                border-radius: 6px;
                background-color: #f0f0f0;
            }

            QPushButton:checked {
                background-color: #3478c8;
                color: white;
                border: 1px solid #3478c8;
            }
        """)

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

        text = text.lower() # lowercase so case doesnt matter 
        filtered = []

        for book in self.books:
            shelf_matches = ( # 1 - check shelves 
                not self.selected_shelves
                or book["shelf"] in self.selected_shelves
            )
            search_matches = (text in book["name"].lower() or text in book["author"].lower()) # 2 - check text 

            if shelf_matches and search_matches:
                filtered.append(book)

        self.populate_table(filtered) # return only matches in table 




