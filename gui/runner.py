import customtkinter as ctk
import gui.pages as pages

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("dark-blue")

class MainApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title('Quantum Emulator')
        self.geometry("2000x1400")
        self.Pages = {
            'title': pages.TitlePage(self),
            'menupage': pages.MenuPage(self),
            'grover': pages.GroverPage(self),
            'shor': pages.ShorsPage(self)
        }
        self.show_page('title')



    def show_page(self, page):
        for p in self.Pages.values():
            p.pack_forget()
        self.Pages[page].pack(fill='both', expand=True)

