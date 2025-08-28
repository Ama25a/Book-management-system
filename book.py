import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import datetime
import json
import os
from typing import List, Dict, Optional
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.patches as patches
from matplotlib.figure import Figure

class Book:
    """Book class to represent individual books"""
    def __init__(self, isbn: str, title: str, author: str, category: str = "General"):
        self.isbn = isbn
        self.title = title
        self.author = author
        self.category = category
        self.is_borrowed = False
        self.borrowed_by = None
        self.due_date = None
        self.borrowed_date = None
    
    def to_dict(self):
        """Convert book to dictionary for JSON storage"""
        return {
            'isbn': self.isbn,
            'title': self.title,
            'author': self.author,
            'category': self.category,
            'is_borrowed': self.is_borrowed,
            'borrowed_by': self.borrowed_by,
            'due_date': self.due_date.isoformat() if self.due_date else None,
            'borrowed_date': self.borrowed_date.isoformat() if self.borrowed_date else None
        }
    
    @classmethod
    def from_dict(cls, data):
        """Create book from dictionary"""
        book = cls(data['isbn'], data['title'], data['author'], data['category'])
        book.is_borrowed = data['is_borrowed']
        book.borrowed_by = data['borrowed_by']
        if data['due_date']:
            book.due_date = datetime.datetime.fromisoformat(data['due_date'])
        if data['borrowed_date']:
            book.borrowed_date = datetime.datetime.fromisoformat(data['borrowed_date'])
        return book

class User:
    """User class for library members"""
    def __init__(self, user_id: str, name: str, email: str):
        self.user_id = user_id
        self.name = name
        self.email = email
        self.borrowed_books = []
    
    def to_dict(self):
        return {
            'user_id': self.user_id,
            'name': self.name,
            'email': self.email,
            'borrowed_books': self.borrowed_books
        }
    
    @classmethod
    def from_dict(cls, data):
        user = cls(data['user_id'], data['name'], data['email'])
        user.borrowed_books = data['borrowed_books']
        return user

class LibraryGUI:
    """Tkinter GUI for the library management system"""
    def __init__(self, library_system):
        self.library = library_system
        self.root = tk.Tk()
        self.root.title("📚 Library Management System")
        self.root.geometry("1200x800")
        self.root.configure(bg='#f0f0f0')
        
        # Set up the GUI
        self.setup_styles()
        self.create_widgets()
        self.refresh_displays()
    
    def setup_styles(self):
        """Configure ttk styles"""
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Configure custom styles
        self.style.configure('Title.TLabel', font=('Arial', 16, 'bold'))
        self.style.configure('Heading.TLabel', font=('Arial', 12, 'bold'))
        self.style.configure('Success.TLabel', foreground='green')
        self.style.configure('Error.TLabel', foreground='red')
    
    def create_widgets(self):
        """Create and arrange GUI widgets"""
        # Main title
        title_label = ttk.Label(self.root, text="📚 Library Management System", style='Title.TLabel')
        title_label.pack(pady=10)
        
        # Create notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Create tabs
        self.create_books_tab()
        self.create_users_tab()
        self.create_transactions_tab()
        self.create_visualization_tab()
        self.create_statistics_tab()
    
    def create_books_tab(self):
        """Create books management tab"""
        books_frame = ttk.Frame(self.notebook)
        self.notebook.add(books_frame, text="📚 Books")
        
        # Left side - Book operations
        left_frame = ttk.Frame(books_frame)
        left_frame.pack(side='left', fill='y', padx=10, pady=10)
        
        ttk.Label(left_frame, text="Book Operations", style='Heading.TLabel').pack(pady=5)
        
        # Add book section
        add_frame = ttk.LabelFrame(left_frame, text="Add New Book", padding=10)
        add_frame.pack(fill='x', pady=5)
        
        ttk.Label(add_frame, text="ISBN:").grid(row=0, column=0, sticky='w')
        self.isbn_entry = ttk.Entry(add_frame, width=20)
        self.isbn_entry.grid(row=0, column=1, padx=5)
        
        ttk.Label(add_frame, text="Title:").grid(row=1, column=0, sticky='w')
        self.title_entry = ttk.Entry(add_frame, width=20)
        self.title_entry.grid(row=1, column=1, padx=5)
        
        ttk.Label(add_frame, text="Author:").grid(row=2, column=0, sticky='w')
        self.author_entry = ttk.Entry(add_frame, width=20)
        self.author_entry.grid(row=2, column=1, padx=5)
        
        ttk.Label(add_frame, text="Category:").grid(row=3, column=0, sticky='w')
        self.category_entry = ttk.Entry(add_frame, width=20)
        self.category_entry.grid(row=3, column=1, padx=5)
        self.category_entry.insert(0, "General")
        
        ttk.Button(add_frame, text="Add Book", command=self.add_book).grid(row=4, column=0, columnspan=2, pady=5)
        
        # Search section
        search_frame = ttk.LabelFrame(left_frame, text="Search Books", padding=10)
        search_frame.pack(fill='x', pady=5)
        
        self.search_entry = ttk.Entry(search_frame, width=25)
        self.search_entry.pack(side='left', padx=5)
        ttk.Button(search_frame, text="Search", command=self.search_books).pack(side='left')
        ttk.Button(search_frame, text="Clear", command=self.clear_search).pack(side='left', padx=5)
        
        # Book operations
        ops_frame = ttk.LabelFrame(left_frame, text="Book Operations", padding=10)
        ops_frame.pack(fill='x', pady=5)
        
        ttk.Button(ops_frame, text="Update Selected", command=self.update_book).pack(fill='x', pady=2)
        ttk.Button(ops_frame, text="Delete Selected", command=self.delete_book).pack(fill='x', pady=2)
        
        # Right side - Book list
        right_frame = ttk.Frame(books_frame)
        right_frame.pack(side='right', fill='both', expand=True, padx=10, pady=10)
        
        ttk.Label(right_frame, text="Book Collection", style='Heading.TLabel').pack()
        
        # Treeview for books
        self.books_tree = ttk.Treeview(right_frame, columns=('ISBN', 'Title', 'Author', 'Category', 'Status'), show='headings', height=15)
        
        # Configure columns
        self.books_tree.heading('ISBN', text='ISBN')
        self.books_tree.heading('Title', text='Title')
        self.books_tree.heading('Author', text='Author')
        self.books_tree.heading('Category', text='Category')
        self.books_tree.heading('Status', text='Status')
        
        self.books_tree.column('ISBN', width=120)
        self.books_tree.column('Title', width=200)
        self.books_tree.column('Author', width=150)
        self.books_tree.column('Category', width=100)
        self.books_tree.column('Status', width=100)
        
        # Scrollbar for books tree
        books_scroll = ttk.Scrollbar(right_frame, orient='vertical', command=self.books_tree.yview)
        self.books_tree.configure(yscrollcommand=books_scroll.set)
        
        self.books_tree.pack(side='left', fill='both', expand=True)
        books_scroll.pack(side='right', fill='y')
    
    def create_users_tab(self):
        """Create users management tab"""
        users_frame = ttk.Frame(self.notebook)
        self.notebook.add(users_frame, text="👥 Users")
        
        # Left side - User operations
        left_frame = ttk.Frame(users_frame)
        left_frame.pack(side='left', fill='y', padx=10, pady=10)
        
        ttk.Label(left_frame, text="User Operations", style='Heading.TLabel').pack(pady=5)
        
        # Add user section
        add_frame = ttk.LabelFrame(left_frame, text="Add New User", padding=10)
        add_frame.pack(fill='x', pady=5)
        
        ttk.Label(add_frame, text="User ID:").grid(row=0, column=0, sticky='w')
        self.user_id_entry = ttk.Entry(add_frame, width=20)
        self.user_id_entry.grid(row=0, column=1, padx=5)
        
        ttk.Label(add_frame, text="Name:").grid(row=1, column=0, sticky='w')
        self.user_name_entry = ttk.Entry(add_frame, width=20)
        self.user_name_entry.grid(row=1, column=1, padx=5)
        
        ttk.Label(add_frame, text="Email:").grid(row=2, column=0, sticky='w')
        self.user_email_entry = ttk.Entry(add_frame, width=20)
        self.user_email_entry.grid(row=2, column=1, padx=5)
        
        ttk.Button(add_frame, text="Add User", command=self.add_user).grid(row=3, column=0, columnspan=2, pady=5)
        
        # Right side - User list
        right_frame = ttk.Frame(users_frame)
        right_frame.pack(side='right', fill='both', expand=True, padx=10, pady=10)
        
        ttk.Label(right_frame, text="Registered Users", style='Heading.TLabel').pack()
        
        # Treeview for users
        self.users_tree = ttk.Treeview(right_frame, columns=('ID', 'Name', 'Email', 'Books'), show='headings', height=15)
        
        # Configure columns
        self.users_tree.heading('ID', text='User ID')
        self.users_tree.heading('Name', text='Name')
        self.users_tree.heading('Email', text='Email')
        self.users_tree.heading('Books', text='Books Borrowed')
        
        self.users_tree.column('ID', width=100)
        self.users_tree.column('Name', width=150)
        self.users_tree.column('Email', width=200)
        self.users_tree.column('Books', width=100)
        
        # Scrollbar for users tree
        users_scroll = ttk.Scrollbar(right_frame, orient='vertical', command=self.users_tree.yview)
        self.users_tree.configure(yscrollcommand=users_scroll.set)
        
        self.users_tree.pack(side='left', fill='both', expand=True)
        users_scroll.pack(side='right', fill='y')
    
    def create_transactions_tab(self):
        """Create transactions tab"""
        trans_frame = ttk.Frame(self.notebook)
        self.notebook.add(trans_frame, text="📤📥 Transactions")
        
        # Left side - Transaction operations
        left_frame = ttk.Frame(trans_frame)
        left_frame.pack(side='left', fill='y', padx=10, pady=10)
        
        ttk.Label(left_frame, text="Book Transactions", style='Heading.TLabel').pack(pady=5)
        
        # Borrow book section
        borrow_frame = ttk.LabelFrame(left_frame, text="Borrow Book", padding=10)
        borrow_frame.pack(fill='x', pady=5)
        
        ttk.Label(borrow_frame, text="ISBN:").grid(row=0, column=0, sticky='w')
        self.borrow_isbn_entry = ttk.Entry(borrow_frame, width=20)
        self.borrow_isbn_entry.grid(row=0, column=1, padx=5)
        
        ttk.Label(borrow_frame, text="User ID:").grid(row=1, column=0, sticky='w')
        self.borrow_user_entry = ttk.Entry(borrow_frame, width=20)
        self.borrow_user_entry.grid(row=1, column=1, padx=5)
        
        ttk.Label(borrow_frame, text="Days:").grid(row=2, column=0, sticky='w')
        self.borrow_days_entry = ttk.Entry(borrow_frame, width=20)
        self.borrow_days_entry.grid(row=2, column=1, padx=5)
        self.borrow_days_entry.insert(0, "14")
        
        ttk.Button(borrow_frame, text="Borrow Book", command=self.borrow_book).grid(row=3, column=0, columnspan=2, pady=5)
        
        # Return book section
        return_frame = ttk.LabelFrame(left_frame, text="Return Book", padding=10)
        return_frame.pack(fill='x', pady=5)
        
        ttk.Label(return_frame, text="ISBN:").grid(row=0, column=0, sticky='w')
        self.return_isbn_entry = ttk.Entry(return_frame, width=20)
        self.return_isbn_entry.grid(row=0, column=1, padx=5)
        
        ttk.Button(return_frame, text="Return Book", command=self.return_book).grid(row=1, column=0, columnspan=2, pady=5)
        
        # Right side - Current transactions
        right_frame = ttk.Frame(trans_frame)
        right_frame.pack(side='right', fill='both', expand=True, padx=10, pady=10)
        
        ttk.Label(right_frame, text="Current Borrowed Books", style='Heading.TLabel').pack()
        
        # Treeview for borrowed books
        self.borrowed_tree = ttk.Treeview(right_frame, columns=('ISBN', 'Title', 'Borrower', 'Due Date', 'Status'), show='headings', height=15)
        
        # Configure columns
        self.borrowed_tree.heading('ISBN', text='ISBN')
        self.borrowed_tree.heading('Title', text='Title')
        self.borrowed_tree.heading('Borrower', text='Borrowed By')
        self.borrowed_tree.heading('Due Date', text='Due Date')
        self.borrowed_tree.heading('Status', text='Status')
        
        self.borrowed_tree.column('ISBN', width=120)
        self.borrowed_tree.column('Title', width=200)
        self.borrowed_tree.column('Borrower', width=100)
        self.borrowed_tree.column('Due Date', width=100)
        self.borrowed_tree.column('Status', width=80)
        
        # Scrollbar for borrowed tree
        borrowed_scroll = ttk.Scrollbar(right_frame, orient='vertical', command=self.borrowed_tree.yview)
        self.borrowed_tree.configure(yscrollcommand=borrowed_scroll.set)
        
        self.borrowed_tree.pack(side='left', fill='both', expand=True)
        borrowed_scroll.pack(side='right', fill='y')
    
    def create_visualization_tab(self):
        """Create visualization tab"""
        viz_frame = ttk.Frame(self.notebook)
        self.notebook.add(viz_frame, text="📊 Visualizations")
        
        # Control buttons
        control_frame = ttk.Frame(viz_frame)
        control_frame.pack(fill='x', padx=10, pady=5)
        
        ttk.Button(control_frame, text="📚 Show Bookshelf", command=self.show_bookshelf).pack(side='left', padx=5)
        ttk.Button(control_frame, text="📈 Category Chart", command=self.show_category_chart).pack(side='left', padx=5)
        ttk.Button(control_frame, text="🔄 Refresh", command=self.refresh_visualization).pack(side='left', padx=5)
        
        # Canvas for matplotlib
        self.viz_canvas_frame = ttk.Frame(viz_frame)
        self.viz_canvas_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        # Initialize with bookshelf view
        self.current_viz = 'bookshelf'
        self.show_bookshelf()
    
    def create_statistics_tab(self):
        """Create statistics tab"""
        stats_frame = ttk.Frame(self.notebook)
        self.notebook.add(stats_frame, text="📈 Statistics")
        
        # Statistics display
        self.stats_text = tk.Text(stats_frame, height=20, width=80, font=('Courier', 12))
        stats_scroll = ttk.Scrollbar(stats_frame, orient='vertical', command=self.stats_text.yview)
        self.stats_text.configure(yscrollcommand=stats_scroll.set)
        
        self.stats_text.pack(side='left', fill='both', expand=True, padx=10, pady=10)
        stats_scroll.pack(side='right', fill='y', pady=10)
        
        # Refresh button
        ttk.Button(stats_frame, text="🔄 Refresh Statistics", command=self.refresh_statistics).pack(pady=10)
    
    def add_book(self):
        """Add a new book"""
        isbn = self.isbn_entry.get().strip()
        title = self.title_entry.get().strip()
        author = self.author_entry.get().strip()
        category = self.category_entry.get().strip() or "General"
        
        if not all([isbn, title, author]):
            messagebox.showerror("Error", "Please fill in all required fields!")
            return
        
        if self.library.add_book(isbn, title, author, category):
            messagebox.showinfo("Success", f"Book '{title}' added successfully!")
            # Clear entries
            self.isbn_entry.delete(0, tk.END)
            self.title_entry.delete(0, tk.END)
            self.author_entry.delete(0, tk.END)
            self.category_entry.delete(0, tk.END)
            self.category_entry.insert(0, "General")
            self.refresh_displays()
        else:
            messagebox.showerror("Error", f"Book with ISBN {isbn} already exists!")
    
    def add_user(self):
        """Add a new user"""
        user_id = self.user_id_entry.get().strip()
        name = self.user_name_entry.get().strip()
        email = self.user_email_entry.get().strip()
        
        if not all([user_id, name, email]):
            messagebox.showerror("Error", "Please fill in all fields!")
            return
        
        if self.library.add_user(user_id, name, email):
            messagebox.showinfo("Success", f"User '{name}' added successfully!")
            # Clear entries
            self.user_id_entry.delete(0, tk.END)
            self.user_name_entry.delete(0, tk.END)
            self.user_email_entry.delete(0, tk.END)
            self.refresh_displays()
        else:
            messagebox.showerror("Error", f"User with ID {user_id} already exists!")
    
    def search_books(self):
        """Search for books"""
        query = self.search_entry.get().strip()
        if not query:
            self.refresh_books_tree()
            return
        
        results = self.library.search_books(query)
        self.populate_books_tree(results)
    
    def clear_search(self):
        """Clear search and show all books"""
        self.search_entry.delete(0, tk.END)
        self.refresh_books_tree()
    
    def update_book(self):
        """Update selected book"""
        selection = self.books_tree.selection()
        if not selection:
            messagebox.showerror("Error", "Please select a book to update!")
            return
        
        item = self.books_tree.item(selection[0])
        isbn = item['values'][0]
        
        # Create update dialog
        dialog = tk.Toplevel(self.root)
        dialog.title("Update Book")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()
        
        book = self.library.find_book_by_isbn(isbn)
        if not book:
            messagebox.showerror("Error", "Book not found!")
            dialog.destroy()
            return
        
        # Update form
        ttk.Label(dialog, text="Update Book Information", style='Heading.TLabel').pack(pady=10)
        
        frame = ttk.Frame(dialog)
        frame.pack(padx=20, pady=10)
        
        ttk.Label(frame, text="Title:").grid(row=0, column=0, sticky='w', pady=5)
        title_var = tk.StringVar(value=book.title)
        title_entry = ttk.Entry(frame, textvariable=title_var, width=30)
        title_entry.grid(row=0, column=1, padx=5, pady=5)
        
        ttk.Label(frame, text="Author:").grid(row=1, column=0, sticky='w', pady=5)
        author_var = tk.StringVar(value=book.author)
        author_entry = ttk.Entry(frame, textvariable=author_var, width=30)
        author_entry.grid(row=1, column=1, padx=5, pady=5)
        
        ttk.Label(frame, text="Category:").grid(row=2, column=0, sticky='w', pady=5)
        category_var = tk.StringVar(value=book.category)
        category_entry = ttk.Entry(frame, textvariable=category_var, width=30)
        category_entry.grid(row=2, column=1, padx=5, pady=5)
        
        def save_update():
            new_title = title_var.get().strip()
            new_author = author_var.get().strip()
            new_category = category_var.get().strip()
            
            if self.library.update_book(isbn, new_title, new_author, new_category):
                messagebox.showinfo("Success", "Book updated successfully!")
                dialog.destroy()
                self.refresh_displays()
            else:
                messagebox.showerror("Error", "Failed to update book!")
        
        button_frame = ttk.Frame(dialog)
        button_frame.pack(pady=20)
        
        ttk.Button(button_frame, text="Save", command=save_update).pack(side='left', padx=5)
        ttk.Button(button_frame, text="Cancel", command=dialog.destroy).pack(side='left', padx=5)
    
    def delete_book(self):
        """Delete selected book"""
        selection = self.books_tree.selection()
        if not selection:
            messagebox.showerror("Error", "Please select a book to delete!")
            return
        
        item = self.books_tree.item(selection[0])
        isbn = item['values'][0]
        title = item['values'][1]
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{title}'?"):
            if self.library.delete_book(isbn):
                messagebox.showinfo("Success", f"Book '{title}' deleted successfully!")
                self.refresh_displays()
            else:
                messagebox.showerror("Error", "Failed to delete book!")
    
    def borrow_book(self):
        """Borrow a book"""
        isbn = self.borrow_isbn_entry.get().strip()
        user_id = self.borrow_user_entry.get().strip()
        
        try:
            days = int(self.borrow_days_entry.get().strip() or "14")
        except ValueError:
            days = 14
        
        if not all([isbn, user_id]):
            messagebox.showerror("Error", "Please enter ISBN and User ID!")
            return
        
        if self.library.borrow_book(isbn, user_id, days):
            messagebox.showinfo("Success", "Book borrowed successfully!")
            # Clear entries
            self.borrow_isbn_entry.delete(0, tk.END)
            self.borrow_user_entry.delete(0, tk.END)
            self.refresh_displays()
        else:
            messagebox.showerror("Error", "Failed to borrow book!")
    
    def return_book(self):
        """Return a book"""
        isbn = self.return_isbn_entry.get().strip()
        
        if not isbn:
            messagebox.showerror("Error", "Please enter ISBN!")
            return
        
        if self.library.return_book(isbn):
            messagebox.showinfo("Success", "Book returned successfully!")
            self.return_isbn_entry.delete(0, tk.END)
            self.refresh_displays()
        else:
            messagebox.showerror("Error", "Failed to return book!")
    
    def refresh_displays(self):
        """Refresh all displays"""
        self.refresh_books_tree()
        self.refresh_users_tree()
        self.refresh_borrowed_tree()
        self.refresh_statistics()
        self.refresh_visualization()
    
    def refresh_books_tree(self):
        """Refresh books treeview"""
        self.populate_books_tree(self.library.books)
    
    def populate_books_tree(self, books):
        """Populate books treeview with given books"""
        # Clear existing items
        for item in self.books_tree.get_children():
            self.books_tree.delete(item)
        
        # Add books
        for book in books:
            status = "🔴 BORROWED" if book.is_borrowed else "🟢 AVAILABLE"
            self.books_tree.insert('', 'end', values=(book.isbn, book.title, book.author, book.category, status))
    
    def refresh_users_tree(self):
        """Refresh users treeview"""
        # Clear existing items
        for item in self.users_tree.get_children():
            self.users_tree.delete(item)
        
        # Add users
        for user in self.library.users:
            books_count = len(user.borrowed_books)
            self.users_tree.insert('', 'end', values=(user.user_id, user.name, user.email, books_count))
    
    def refresh_borrowed_tree(self):
        """Refresh borrowed books treeview"""
        # Clear existing items
        for item in self.borrowed_tree.get_children():
            self.borrowed_tree.delete(item)
        
        # Add borrowed books
        for book in self.library.books:
            if book.is_borrowed:
                user = self.library.find_user(book.borrowed_by)
                user_name = user.name if user else "Unknown"
                due_date = book.due_date.strftime('%Y-%m-%d') if book.due_date else "N/A"
                
                # Check if overdue
                status = "⚠️ OVERDUE" if book.due_date and datetime.datetime.now() > book.due_date else "📅 ON TIME"
                
                self.borrowed_tree.insert('', 'end', values=(book.isbn, book.title, user_name, due_date, status))
    
    def show_bookshelf(self):
        """Show bookshelf visualization"""
        self.current_viz = 'bookshelf'
        self.refresh_visualization()
    
    def show_category_chart(self):
        """Show category chart"""
        self.current_viz = 'category'
        self.refresh_visualization()
    
    def refresh_visualization(self):
        """Refresh current visualization"""
        # Clear previous canvas
        for widget in self.viz_canvas_frame.winfo_children():
            widget.destroy()
        
        if self.current_viz == 'bookshelf':
            self.draw_bookshelf()
        elif self.current_viz == 'category':
            self.draw_category_chart()
    
    def draw_bookshelf(self):
        """Draw bookshelf visualization"""
        fig = Figure(figsize=(12, 8), facecolor='lightblue')
        ax = fig.add_subplot(111)
        
        # Draw bookshelf
        shelf_y = 0.3
        ax.plot([0.1, 0.9], [shelf_y, shelf_y], 'brown', linewidth=8)
        
        # Draw books
        books_to_show = self.library.books[:15]  # Show max 15 books
        colors = ['red', 'green', 'blue', 'orange', 'purple', 'pink', 'yellow', 'cyan', 'magenta', 'lime', 'navy', 'maroon', 'olive', 'teal', 'silver']
        
        book_width = 0.05
        start_x = 0.15
        
        for i, book in enumerate(books_to_show):
            x = start_x + (i * (book_width + 0.01))
            color = 'gray' if book.is_borrowed else colors[i % len(colors)]
            
            # Draw book
            rect = patches.Rectangle((x, shelf_y), book_width, 0.4, 
                                   linewidth=1, edgecolor='black', facecolor=color)
            ax.add_patch(rect)
            
            # Add title (rotated)
            ax.text(x + book_width/2, shelf_y + 0.2, book.title[:8], 
                   rotation=90, ha='center', va='center', fontsize=8, fontweight='bold', color='white')
        
        # Add title and statistics
        ax.set_title('📚 Library Book Collection', fontsize=18, fontweight='bold', pad=20)
        
        total_books = len(self.library.books)
        borrowed_books = len([b for b in self.library.books if b.is_borrowed])
        available_books = total_books - borrowed_books
        
        ax.text(0.5, 0.15, f'Total Books: {total_books} | Available: {available_books} | Borrowed: {borrowed_books}', 
               ha='center', va='center', fontsize=14, transform=ax.transAxes)
        
        # Add legend
        ax.text(0.1, 0.05, '🟦 Available Books | ⬜ Borrowed Books', 
               ha='left', va='center', fontsize=12, transform=ax.transAxes)
        
        ax.set_xlim(0, 1)
        ax.set_ylim(0, 1)
        ax.axis('off')
        
        # Embed in tkinter
        canvas = FigureCanvasTkAgg(fig, self.viz_canvas_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
    
    def draw_category_chart(self):
        """Draw category chart"""
        # Count books by category
        categories = {}
        for book in self.library.books:
            categories[book.category] = categories.get(book.category, 0) + 1
        
        if not categories:
            fig = Figure(figsize=(12, 8))
            ax = fig.add_subplot(111)
            ax.text(0.5, 0.5, 'No books to display', ha='center', va='center', fontsize=16)
            ax.axis('off')
        else:
            fig = Figure(figsize=(12, 8))
            ax = fig.add_subplot(111)
            
            category_names = list(categories.keys())
            counts = list(categories.values())
            colors = ['red', 'green', 'blue', 'orange', 'purple', 'pink', 'yellow', 'cyan']
            
            bars = ax.bar(category_names, counts, color=[colors[i % len(colors)] for i in range(len(category_names))])
            
            # Add value labels on bars
            for bar, count in zip(bars, counts):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height + 0.1,
                       str(count), ha='center', va='bottom', fontweight='bold')
            
            ax.set_title('📊 Books by Category', fontsize=18, fontweight='bold', pad=20)
            ax.set_xlabel('Category', fontsize=12)
            ax.set_ylabel('Number of Books', fontsize=12)
            
            # Rotate x-axis labels if needed
            plt.setp(ax.get_xticklabels(), rotation=45, ha='right')
        
        # Embed in tkinter
        canvas = FigureCanvasTkAgg(fig, self.viz_canvas_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
    
    def refresh_statistics(self):
        """Refresh statistics display"""
        self.stats_text.delete(1.0, tk.END)
        
        total_books = len(self.library.books)
        borrowed_books = len([b for b in self.library.books if b.is_borrowed])
        available_books = total_books - borrowed_books
        total_users = len(self.library.users)
        
        # Calculate overdue books
        overdue_books = 0
        for book in self.library.books:
            if book.is_borrowed and book.due_date and datetime.datetime.now() > book.due_date:
                overdue_books += 1
        
        # Category breakdown
        categories = {}
        for book in self.library.books:
            categories[book.category] = categories.get(book.category, 0) + 1
        
        # Most active users
        user_activity = {}
        for user in self.library.users:
            user_activity[user.name] = len(user.borrowed_books)
        
        stats_text = f"""
{'='*60}
📊 LIBRARY STATISTICS
{'='*60}

📚 BOOK STATISTICS:
   Total Books: {total_books}
   Available Books: {available_books}
   Borrowed Books: {borrowed_books}
   Overdue Books: {overdue_books}

👥 USER STATISTICS:
   Total Users: {total_users}
   Active Borrowers: {len([u for u in self.library.users if u.borrowed_books])}

📈 BOOKS BY CATEGORY:
"""
        
        for category, count in sorted(categories.items()):
            percentage = (count / total_books * 100) if total_books > 0 else 0
            stats_text += f"   {category}: {count} ({percentage:.1f}%)\n"
        
        if user_activity:
            stats_text += f"\n🏆 MOST ACTIVE USERS:\n"
            sorted_users = sorted(user_activity.items(), key=lambda x: x[1], reverse=True)
            for i, (name, count) in enumerate(sorted_users[:5], 1):
                stats_text += f"   {i}. {name}: {count} book(s)\n"
        
        # Recent activity (borrowed books)
        stats_text += f"\n📅 RECENT BORROWINGS:\n"
        recent_borrows = [b for b in self.library.books if b.is_borrowed]
        recent_borrows.sort(key=lambda x: x.borrowed_date or datetime.datetime.min, reverse=True)
        
        for book in recent_borrows[:10]:
            user = self.library.find_user(book.borrowed_by)
            user_name = user.name if user else "Unknown"
            borrow_date = book.borrowed_date.strftime('%Y-%m-%d') if book.borrowed_date else "Unknown"
            due_date = book.due_date.strftime('%Y-%m-%d') if book.due_date else "Unknown"
            
            overdue_marker = " ⚠️ OVERDUE" if book.due_date and datetime.datetime.now() > book.due_date else ""
            stats_text += f"   📖 {book.title} - {user_name} (Due: {due_date}){overdue_marker}\n"
        
        stats_text += f"\n{'='*60}\n"
        stats_text += f"Last Updated: {datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"
        
        self.stats_text.insert(1.0, stats_text)
    
    def run(self):
        """Start the GUI application"""
        self.root.mainloop()

class LibrarySystem:
    """Main library management system"""
    def __init__(self):
        self.books: List[Book] = []
        self.users: List[User] = []
        self.data_file = "library_data.json"
        self.load_data()
    
    def save_data(self):
        """Save library data to JSON file"""
        data = {
            'books': [book.to_dict() for book in self.books],
            'users': [user.to_dict() for user in self.users]
        }
        with open(self.data_file, 'w') as f:
            json.dump(data, f, indent=2)
    
    def load_data(self):
        """Load library data from JSON file"""
        if os.path.exists(self.data_file):
            try:
                with open(self.data_file, 'r') as f:
                    data = json.load(f)
                self.books = [Book.from_dict(book_data) for book_data in data.get('books', [])]
                self.users = [User.from_dict(user_data) for user_data in data.get('users', [])]
            except Exception as e:
                print(f"Error loading data: {e}")
    
    def add_book(self, isbn: str, title: str, author: str, category: str = "General") -> bool:
        """Add a new book to the library"""
        # Check for duplicate ISBN
        if any(book.isbn == isbn for book in self.books):
            return False
        
        book = Book(isbn, title, author, category)
        self.books.append(book)
        self.save_data()
        return True
    
    def delete_book(self, isbn: str) -> bool:
        """Delete a book from the library"""
        for i, book in enumerate(self.books):
            if book.isbn == isbn:
                if book.is_borrowed:
                    return False
                
                del self.books[i]
                self.save_data()
                return True
        return False
    
    def update_book(self, isbn: str, title: str = None, author: str = None, category: str = None) -> bool:
        """Update book details"""
        book = self.find_book_by_isbn(isbn)
        if not book:
            return False
        
        if title:
            book.title = title
        if author:
            book.author = author
        if category:
            book.category = category
        
        self.save_data()
        return True
    
    def find_book_by_isbn(self, isbn: str) -> Optional[Book]:
        """Find a book by ISBN"""
        for book in self.books:
            if book.isbn == isbn:
                return book
        return None
    
    def search_books(self, query: str) -> List[Book]:
        """Search books by title, author, or category"""
        query = query.lower()
        results = []
        for book in self.books:
            if (query in book.title.lower() or 
                query in book.author.lower() or 
                query in book.category.lower()):
                results.append(book)
        return results
    
    def add_user(self, user_id: str, name: str, email: str) -> bool:
        """Add a new user"""
        if any(user.user_id == user_id for user in self.users):
            return False
        
        user = User(user_id, name, email)
        self.users.append(user)
        self.save_data()
        return True
    
    def find_user(self, user_id: str) -> Optional[User]:
        """Find a user by ID"""
        for user in self.users:
            if user.user_id == user_id:
                return user
        return None
    
    def borrow_book(self, isbn: str, user_id: str, days: int = 14) -> bool:
        """Borrow a book"""
        book = self.find_book_by_isbn(isbn)
        user = self.find_user(user_id)
        
        if not book or not user or book.is_borrowed:
            return False
        
        # Borrow the book
        book.is_borrowed = True
        book.borrowed_by = user_id
        book.borrowed_date = datetime.datetime.now()
        book.due_date = book.borrowed_date + datetime.timedelta(days=days)
        
        user.borrowed_books.append(isbn)
        
        self.save_data()
        return True
    
    def return_book(self, isbn: str) -> bool:
        """Return a borrowed book"""
        book = self.find_book_by_isbn(isbn)
        
        if not book or not book.is_borrowed:
            return False
        
        # Find the user and remove book from their list
        user = self.find_user(book.borrowed_by)
        if user and isbn in user.borrowed_books:
            user.borrowed_books.remove(isbn)
        
        # Return the book
        book.is_borrowed = False
        book.borrowed_by = None
        book.borrowed_date = None
        book.due_date = None
        
        self.save_data()
        return True

# Demo function to add sample data
def setup_demo_data(library):
    """Add sample books and users for demonstration"""
    # Add sample books
    sample_books = [
        ("978-0-123456-78-9", "Python Programming", "John Smith", "Programming"),
        ("978-0-234567-89-0", "Data Structures", "Jane Doe", "Computer Science"),
        ("978-0-345678-90-1", "The Great Gatsby", "F. Scott Fitzgerald", "Fiction"),
        ("978-0-456789-01-2", "To Kill a Mockingbird", "Harper Lee", "Fiction"),
        ("978-0-567890-12-3", "Machine Learning", "Andrew Ng", "AI/ML"),
        ("978-0-678901-23-4", "Web Development", "Sarah Johnson", "Programming"),
        ("978-0-789012-34-5", "Database Design", "Michael Brown", "Database"),
        ("978-0-890123-45-6", "Algorithms", "Robert Sedgewick", "Computer Science"),
        ("978-0-901234-56-7", "Clean Code", "Robert Martin", "Programming"),
        ("978-0-012345-67-8", "Design Patterns", "Gang of Four", "Software Engineering")
    ]
    
    for isbn, title, author, category in sample_books:
        library.add_book(isbn, title, author, category)
    
    # Add sample users
    sample_users = [
        ("USER001", "Alice Johnson", "alice@email.com"),
        ("USER002", "Bob Wilson", "bob@email.com"),
        ("USER003", "Carol Davis", "carol@email.com"),
        ("USER004", "David Miller", "david@email.com"),
        ("USER005", "Emma Brown", "emma@email.com")
    ]
    
    for user_id, name, email in sample_users:
        library.add_user(user_id, name, email)
    
    # Borrow some books for demonstration
    library.borrow_book("978-0-123456-78-9", "USER001", 14)
    library.borrow_book("978-0-345678-90-1", "USER002", 21)
    library.borrow_book("978-0-567890-12-3", "USER003", 10)

def main():
    """Main function to start the application"""
    print("🚀 Starting Library Management System with Tkinter GUI...")
    
    # Create library system
    library = LibrarySystem()
    
    # Setup demo data if no existing data
    if not library.books:
        import tkinter.messagebox as mb
        root = tk.Tk()
        root.withdraw()  # Hide the root window
        
        setup_demo = mb.askyesno("Demo Data", 
                                "📚 No existing data found. Would you like to set up demo data?")
        root.destroy()
        
        if setup_demo:
            setup_demo_data(library)
            print("✅ Demo data setup complete!")
    
    # Create and run GUI
    gui = LibraryGUI(library)
    gui.run()

if __name__ == "__main__":
    main()