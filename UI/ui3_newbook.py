
from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QLabel,
    QPushButton,
    QMessageBox, 
    QHBoxLayout, 
    QButtonGroup, 
    QLineEdit, 
    QTableWidgetItem, 
    QTableWidget, 
    QHeaderView, 
    QAbstractItemView
)

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import database

from datetime import date

from PySide6.QtCore import Qt, QTimer


# make the add new book window 
class NewbooksTab(QWidget):

    def __init__(self):

        super().__init__()

        self.selected_shelf = None # no shelves selected when we start 
        self.recording = False # not recording when we start 

        self.animation_state = 0
        self.animation_timer = QTimer(self)
        self.animation_timer.timeout.connect(self.animate_recording)
        self.animation_timer.setInterval(250)  # milliseconds

        self.setup_newbook_tab() # fill in contents defined below 
        self.load_shelves()

    def setup_newbook_tab(self):

        layout = QVBoxLayout(self) # place the layout in the tab
        
        # page title 
        header_label = QLabel("Add new books") # make the header label
        header_label.setObjectName("pageTitle") # set the object name for styling
        layout.addWidget(header_label) # add the header label to the layout

        # select shelf ----- 

        shelf_heading = QLabel("Choose a shelf") # what i call the option 
        shelf_heading.setObjectName("sectionTitle") 
        layout.addWidget(shelf_heading)
                        
        self.shelf_layout = QHBoxLayout() # layout 

        self.shelf_group = QButtonGroup(self) # group of shelf buttons 
        self.shelf_group.setExclusive(True) # can only pick one shelf 

        layout.addLayout(self.shelf_layout) # actually put it in the UI 


        # add book method ----- 

        method_heading = QLabel("Choose a method") # what i call the option 
        method_heading.setObjectName("sectionTitle") 
        layout.addWidget(method_heading)

        self.method_layout = QHBoxLayout() # layout 

            # with voice recording 

        vocal_layout = QVBoxLayout() # make new box 

        vocal_label = QLabel("Vocal") # name 
        vocal_label.setObjectName("subsectionTitle") 
        vocal_layout.addWidget(vocal_label) # add label 

        self.record_button = QPushButton("Click to start recording")
        self.record_button.setObjectName("recordButton")
        self.record_button.clicked.connect(self.toggle_recording) # toggle on 
        vocal_layout.addWidget(self.record_button) # add button 

        # are we recording? 
        self.recording_indicator = QLabel("●")
        self.recording_indicator.setObjectName("recordingIndicator")
        self.recording_indicator.setAlignment(Qt.AlignCenter) # in the middle 
        vocal_layout.addWidget(self.recording_indicator)
        self.method_layout.addLayout(vocal_layout) #add to ui 

            # manually 

        manual_layout = QVBoxLayout()

        manual_label = QLabel("Manually") # title 
        manual_label.setObjectName("subsectionTitle")
        manual_layout.addWidget(manual_label)

        self.author_input = QLineEdit() # insert author 
        self.author_input.setPlaceholderText("Author")
        manual_layout.addWidget(self.author_input)

        self.title_input = QLineEdit() # insert title 
        self.title_input.setPlaceholderText("Title")
        self.title_input.returnPressed.connect(self.add_book)
        manual_layout.addWidget(self.title_input)

        self.add_button = QPushButton("Add")
        self.add_button.setObjectName("addBookButton")
        self.add_button.setEnabled(False)  # does not work if shelf not clicked first 
        self.add_button.clicked.connect(self.add_book)
        manual_layout.addWidget(self.add_button)

        self.method_layout.addLayout(manual_layout) # add to bigger box 

        layout.addLayout(self.method_layout) # add whole method box to ui 
        

        # table of candidates 

        candidates_heading = QLabel("New books") # what i call the option 
        candidates_heading.setObjectName("sectionTitle") 
        layout.addWidget(candidates_heading)
        
        self.candidates_layout = QHBoxLayout() # layout 

        self.candidates_table = QTableWidget(0, 5) # make the table 4 cols: 
        # author, title, type, shelf  

        self.candidates_table.setHorizontalHeaderLabels(
            ["Author", "Title", "Type", "Shelf", "Date added"]
        )
        self.candidates_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.Stretch # stretch table
        )
        self.candidates_table.setSelectionBehavior(
            QAbstractItemView.SelectRows
        ) # can select a row 

        self.candidates_table.setEditTriggers(
            QAbstractItemView.DoubleClicked |
            QAbstractItemView.EditKeyPressed
        ) # double click to edit 

        layout.addWidget(self.candidates_table) # add to ui 

        self.delete_button = QPushButton("Delete selected")
        self.delete_button.setObjectName("deleteButton")
        self.delete_button.clicked.connect(self.delete_selected)
        self.candidates_layout.addWidget(self.delete_button)

        self.candidates_layout.addStretch()

        self.clear_button = QPushButton("Clear")
        self.clear_button.setObjectName("clearButton")
        self.clear_button.clicked.connect(self.confirm_clear)
        self.candidates_layout.addWidget(self.clear_button)

        self.commit_button = QPushButton("Commit")
        self.commit_button.setObjectName("commitButton")
        self.commit_button.setEnabled(False)
        self.commit_button.clicked.connect(self.confirm_commit)
        self.candidates_layout.addWidget(self.commit_button)

        layout.addLayout(self.candidates_layout)

        layout.addStretch()

    def load_shelves(self):

        while self.shelf_layout.count():
            item = self.shelf_layout.takeAt(0)

            if item.widget():
                item.widget().deleteLater()

        self.shelves = database.get_shelves()

        for shelf in self.shelves:

            shelf_id = shelf["id"]
            shelf_name = shelf["name"]

            button = QPushButton(shelf_name)
            button.setCheckable(True)

            self.shelf_group.addButton(button)
            self.shelf_layout.addWidget(button)

            button.clicked.connect(
                lambda checked, sid=shelf_id, name=shelf_name:
                    self.select_shelf(sid, name)
            )

    # function to make shelf selected 
    def select_shelf(self, shelf_id, shelf_name):
        self.selected_shelf = shelf_id
        self.add_button.setEnabled(True)

    def toggle_recording(self):

        self.recording = not self.recording # toggle on 

        if self.recording: # if we are recording 
            self.record_button.setText("Click to stop recording")
            self.animation_timer.start()
        else:
            self.record_button.setText("Click to start recording")
            self.recording_indicator.setText("●")
            self.animation_timer.stop()

    def animate_recording(self):
        #  placeholder animation
        symbols = ["●", "◉", "○", "◉"]
        self.recording_indicator.setText(
            symbols[self.animation_state % len(symbols)]
        )
        self.animation_state += 1


    # function to add a book 
    def add_book(self):

        author = self.author_input.text().strip() # get author name 
        title = self.title_input.text().strip() # get title name 
        thetype = "NA" 
        date_today = date.today().isoformat()

        row = self.candidates_table.rowCount() # get row number 
        self.candidates_table.insertRow(row) # make new row 

        self.candidates_table.setItem(
            row, 0, QTableWidgetItem(author)) # author 

        self.candidates_table.setItem(
            row, 1, QTableWidgetItem(title)) # title 

        self.candidates_table.setItem(
            row, 2, QTableWidgetItem(thetype)) # type 

        shelf_item = QTableWidgetItem(
            self.shelf_group.checkedButton().text()
            )
        shelf_item.setData(
            Qt.UserRole,
            self.selected_shelf
            )
        self.candidates_table.setItem(row, 3, shelf_item)

        date_item = QTableWidgetItem(
            date.today().strftime("%d-%m-%Y")
        )
        date_item.setData(Qt.UserRole, date_today)
        self.candidates_table.setItem(row, 4, date_item)

        self.author_input.clear()
        self.title_input.clear()  

        self.commit_button.setEnabled( # turn on commit button 
            self.candidates_table.rowCount() > 0)      

    
    # fn to delete book row from candidates 
    def delete_selected(self):
        selected_rows = sorted(
            set(index.row() for index in
                self.candidates_table.selectionModel().selectedRows()),
            reverse = True
        )
        for row in selected_rows:
            self.candidates_table.removeRow(row)

    # fn to delete all candidates 
    def clear_candidates(self):
        self.candidates_table.setRowCount(0)

    def confirm_clear(self):
        reply = QMessageBox.question(
            self,
            "Clear",
            "Are you sure you want to clear?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.clear_candidates()

    # fn to commit candidates 
    def commit_candidates(self):

        for row in range(self.candidates_table.rowCount()):

            author = self.candidates_table.item(row, 0).text()
            title = self.candidates_table.item(row, 1).text()
            book_type = self.candidates_table.item(row, 2).text()

            shelf_id = self.candidates_table.item(
                row, 3
            ).data(Qt.UserRole)

            date_added = self.candidates_table.item(
                row, 4
            ).data(Qt.UserRole)

            database.add_book(
                author=author,
                title=title,
                book_type=book_type,
                shelf_id=shelf_id,
                date_added=date_added
            )

        self.candidates_table.setRowCount(0)

        self.commit_button.setEnabled(False)

        QMessageBox.information(
            self,
            "Success",
            "Books successfully added to your library!"
        )

    def confirm_commit(self):

        reply = QMessageBox.question(
            self,
            "Commit",
            "Are you sure you want to commit?",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
         )

        if reply == QMessageBox.Yes:
            self.commit_candidates()



            



            