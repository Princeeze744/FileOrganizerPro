# organizer_gui.py - Simple GUI for File Organizer

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
from organizer import main as organize_files

class FileOrganizerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Professional File Organizer")
        self.root.geometry("500x300")
        
        # Create main frame
        main_frame = ttk.Frame(root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="File Organizer", font=("Arial", 16, "bold"))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # Description
        desc_label = ttk.Label(main_frame, 
                              text="This tool organizes files in your selected directories\nbased on their file types.",
                              justify=tk.CENTER)
        desc_label.grid(row=1, column=0, columnspan=2, pady=(0, 20))
        
        # Organize button
        organize_btn = ttk.Button(main_frame, text="Organize Files Now", command=self.start_organization)
        organize_btn.grid(row=2, column=0, columnspan=2, pady=10)
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=3, column=0, columnspan=2, pady=10, sticky=(tk.W, tk.E))
        
        # Status label
        self.status_label = ttk.Label(main_frame, text="Ready to organize")
        self.status_label.grid(row=4, column=0, columnspan=2, pady=10)
        
        # Open config button
        config_btn = ttk.Button(main_frame, text="Edit Configuration", command=self.open_config)
        config_btn.grid(row=5, column=0, pady=20, padx=(0, 10))
        
        # Exit button
        exit_btn = ttk.Button(main_frame, text="Exit", command=root.quit)
        exit_btn.grid(row=5, column=1, pady=20, padx=(10, 0))
        
        # Configure grid weights
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
    
    def start_organization(self):
        self.status_label.config(text="Organizing files...")
        self.progress.start(10)
        
        # Run organization in a separate thread to keep GUI responsive
        thread = threading.Thread(target=self.organize_files_thread)
        thread.daemon = True
        thread.start()
    
    def organize_files_thread(self):
        try:
            organize_files()
            self.root.after(0, self.organization_complete)
        except Exception as e:
            self.root.after(0, self.organization_error, str(e))
    
    def organization_complete(self):
        self.progress.stop()
        self.status_label.config(text="Organization complete!")
        messagebox.showinfo("Success", "Files have been organized successfully!")
    
    def organization_error(self, error_message):
        self.progress.stop()
        self.status_label.config(text="Error during organization")
        messagebox.showerror("Error", f"An error occurred:\n{error_message}")
    
    def open_config(self):
        try:
            os.startfile("config.json")  # Opens with default application
        except Exception as e:
            messagebox.showerror("Error", f"Could not open config file:\n{e}")

if __name__ == "__main__":
    root = tk.Tk()
    app = FileOrganizerGUI(root)
    root.mainloop()