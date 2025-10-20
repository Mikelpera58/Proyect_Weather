import flet as ft

def app_theme()->ft.Theme:
    theme= ft.Theme()
    theme.color_scheme_seed = 'blue'
    theme.use_material3= True
    return theme
    