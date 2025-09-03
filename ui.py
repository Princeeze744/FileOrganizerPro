# ui.py - UI components for the application

import tkinter as tk
from tkinter import ttk, scrolledtext
from styles import COLORS, FONTS, BUTTON_STYLES, FRAME_STYLES, LABEL_STYLES

class ModernButton(tk.Canvas):
    """Modern styled button with hover effects"""
    def __init__(self, parent, text, command, style='primary', width=120, height=40, *args, **kwargs):
        super().__init__(parent, width=width, height=height, highlightthickness=0, *args, **kwargs)
        
        self.command = command
        self.style_config = BUTTON_STYLES.get(style, BUTTON_STYLES['primary'])
        
        # Create button background
        self.background = self.create_rectangle(
            0, 0, width, height,
            fill=self.style_config['background'],
            outline=self.style_config.get('outline', ''),
            width=self.style_config.get('borderwidth', 0),
            radius=self.style_config.get('borderradius', 0)
        )
        
        # Create button text
        self.text_id = self.create_text(
            width/2, height/2,
            text=text,
            fill=self.style_config['foreground'],
            font=self.style_config['font'],
            anchor='center'
        )
        
        # Bind events
        self.bind('<Button-1>', self.on_click)
        self.bind('<Enter>', self.on_enter)
        self.bind('<Leave>', self.on_leave)
        
    def on_click(self, event):
        self.command()
    
    def on_enter(self, event):
        self.itemconfig(self.background, fill=self.style_config.get('hoverbackground', self.style_config['background']))
    
    def on_leave(self, event):
        self.itemconfig(self.background, fill=self.style_config['background'])

class CardFrame(ttk.Frame):
    """Modern card frame with rounded corners"""
    def __init__(self, parent, style='card', *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        
        self.style_config = FRAME_STYLES.get(style, FRAME_STYLES['card'])
        self.configure(style='Card.TFrame')
        
        # Create a style for this card
        style = ttk.Style()
        style.configure('Card.TFrame', 
                       background=self.style_config.get('background', COLORS['bg_secondary']),
                       borderwidth=self.style_config.get('borderwidth', 0),
                       relief=self.style_config.get('relief', 'flat'))

class ModernLabel(tk.Label):
    """Modern styled label"""
    def __init__(self, parent, text, style='normal', *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        
        self.style_config = LABEL_STYLES.get(style, LABEL_STYLES['normal'])
        
        self.configure(
            text=text,
            background=self.style_config['background'],
            foreground=self.style_config['foreground'],
            font=self.style_config['font'],
            anchor='w'
        )

class ModernScrollText(scrolledtext.ScrolledText):
    """Modern styled scrolled text widget"""
    def __init__(self, parent, *args, **kwargs):
        super().__init__(parent, *args, **kwargs)
        
        self.configure(
            bg=COLORS['bg_secondary'],
            fg=COLORS['text_primary'],
            font=FONTS['monospace'],
            relief='flat',
            borderwidth=0,
            highlightthickness=0,
            insertbackground=COLORS['text_primary']
        )