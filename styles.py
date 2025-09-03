# styles.py - Professional color scheme and styling

# Modern color palette
COLORS = {
    # Primary colors
    'primary': '#4F46E5',      # Indigo
    'primary_light': '#6366F1',
    'primary_dark': '#4338CA',
    
    # Secondary colors
    'secondary': '#10B981',    # Emerald
    'secondary_light': '#34D399',
    'secondary_dark': '#059669',
    
    # Accent colors
    'accent': '#F59E0B',       # Amber
    'accent_light': '#FBBF24',
    'accent_dark': '#D97706',
    
    # Status colors
    'success': '#10B981',      # Emerald
    'warning': '#F59E0B',      # Amber
    'error': '#EF4444',        # Red
    'info': '#3B82F6',         # Blue
    
    # Background colors
    'bg_primary': '#1F2937',   # Dark gray
    'bg_secondary': '#374151', # Medium gray
    'bg_tertiary': '#4B5563',  # Light gray
    
    # Text colors
    'text_primary': '#F9FAFB', # White
    'text_secondary': '#E5E7EB', # Light gray
    'text_muted': '#9CA3AF',   # Muted gray
    
    # Border colors
    'border_light': '#4B5563',
    'border_dark': '#374151',
    
    # Special colors
    'highlight': '#8B5CF6',    # Purple
    'highlight_light': '#A78BFA',
}

# Font settings
FONTS = {
    'title': ('Segoe UI', 20, 'bold'),
    'subtitle': ('Segoe UI', 14, 'bold'),
    'normal': ('Segoe UI', 10),
    'small': ('Segoe UI', 9),
    'monospace': ('Consolas', 9),
}

# Effects
EFFECTS = {
    'shadow': {'shadow': True, 'shadow_color': '#000000', 'shadow_offset': (2, 2)},
    'rounded': {'borderradius': 8},
    'hover_lighten': {'hover_color': 'lighten'},
    'hover_darken': {'hover_color': 'darken'},
}

# Button styles
BUTTON_STYLES = {
    'primary': {
        'background': COLORS['primary'],
        'foreground': COLORS['text_primary'],
        'hoverbackground': COLORS['primary_light'],
        'activebackground': COLORS['primary_dark'],
        'font': FONTS['normal'],
        'borderwidth': 0,
        'focuscolor': 'none',
        'padding': (15, 8),
        **EFFECTS['rounded'],
    },
    'secondary': {
        'background': COLORS['bg_secondary'],
        'foreground': COLORS['text_primary'],
        'hoverbackground': COLORS['bg_tertiary'],
        'activebackground': COLORS['bg_secondary'],
        'font': FONTS['normal'],
        'borderwidth': 0,
        'focuscolor': 'none',
        'padding': (15, 8),
        **EFFECTS['rounded'],
    },
    'accent': {
        'background': COLORS['accent'],
        'foreground': COLORS['text_primary'],
        'hoverbackground': COLORS['accent_light'],
        'activebackground': COLORS['accent_dark'],
        'font': FONTS['normal'],
        'borderwidth': 0,
        'focuscolor': 'none',
        'padding': (15, 8),
        **EFFECTS['rounded'],
    },
    'success': {
        'background': COLORS['success'],
        'foreground': COLORS['text_primary'],
        'hoverbackground': COLORS['secondary_light'],
        'activebackground': COLORS['secondary_dark'],
        'font': FONTS['normal'],
        'borderwidth': 0,
        'focuscolor': 'none',
        'padding': (15, 8),
        **EFFECTS['rounded'],
    }
}

# Frame styles
FRAME_STYLES = {
    'primary': {
        'background': COLORS['bg_primary'],
    },
    'card': {
        'background': COLORS['bg_secondary'],
        'borderwidth': 1,
        'relief': 'flat',
        **EFFECTS['rounded'],
    },
    'highlight': {
        'background': COLORS['bg_tertiary'],
        'borderwidth': 1,
        'relief': 'flat',
        **EFFECTS['rounded'],
    }
}

# Label styles
LABEL_STYLES = {
    'title': {
        'background': COLORS['bg_primary'],
        'foreground': COLORS['text_primary'],
        'font': FONTS['title'],
    },
    'subtitle': {
        'background': COLORS['bg_primary'],
        'foreground': COLORS['text_primary'],
        'font': FONTS['subtitle'],
    },
    'normal': {
        'background': COLORS['bg_secondary'],
        'foreground': COLORS['text_primary'],
        'font': FONTS['normal'],
    },
    'muted': {
        'background': COLORS['bg_secondary'],
        'foreground': COLORS['text_muted'],
        'font': FONTS['small'],
    }
}