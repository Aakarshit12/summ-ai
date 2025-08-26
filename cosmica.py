import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk, ImageOps, ImageDraw
from itertools import cycle
from chatbot import ModernChatbotAssistant
try:
    from transformers import TFAutoModelForSeq2SeqLM, AutoTokenizer
    TRANSFORMERS_AVAILABLE = True
except ImportError:
    TRANSFORMERS_AVAILABLE = False
    print("Warning: transformers library not installed. Chat functionality will be limited.")

class Cosmica(tk.Tk):
    def __init__(self):
        super().__init__()
        self.setup_main_window()
        self.preload_chatbot()  # Preload the chatbot
        self.create_gui()

    def setup_main_window(self):
        self.title("NAME AI")
        self.configure(bg='black')
        
        screen_width = self.winfo_screenwidth()
        screen_height = self.winfo_screenheight()
        window_width = 800
        window_height = 1000
        
        center_x = int(screen_width/2 - window_width/2)
        center_y = int(screen_height/2 - window_height/2)
        
        self.geometry(f'{window_width}x{window_height}+{center_x}+{center_y}')

    def preload_chatbot(self):
        # Create a hidden window for the chatbot
        self.chat_window = tk.Toplevel(self)
        self.chat_window.withdraw()  # Hide the window
        self.chat_window.title("Cosmica AI Chat")
        self.chat_window.geometry("800x1000")
        
        # Initialize chatbot in the background
        if TRANSFORMERS_AVAILABLE:
            print("Preloading chatbot and AI model...")
            self.chatbot = ModernChatbotAssistant(self.chat_window, 'your_gif.gif')
            print("Chatbot preloaded successfully!")
        else:
            self.chatbot = None

    def create_gui(self):
        self.main_frame = tk.Frame(self, bg='black')
        self.main_frame.pack(expand=True, fill='both')
        
        # Text frame (left side)
        self.text_frame = tk.Frame(self.main_frame, bg='black')
        self.text_frame.pack(side='left', padx=50, expand=True)

        # Title labels
        self.title_label = tk.Label(
            self.text_frame,
            text="Cosmica",
            font=("Arial", 48, "bold"),
            fg="white",
            bg="black"
        )
        self.title_label.pack()

        self.ai_label = tk.Label(
            self.text_frame,
            text="AI",
            font=("Arial", 48, "bold"),
            fg="white",
            bg="black"
        )
        self.ai_label.pack()

        # GIF frame (right side)
        self.gif_frame = tk.Frame(self.main_frame, bg='black')
        self.gif_frame.pack(side='right', padx=50, expand=True)

        self.setup_gif()

    def setup_gif(self):
        try:
            self.gif_width = 500
            self.gif_height = 400
            
            self.frames = self.load_frames('your_gif.gif', self.gif_width, self.gif_height)
            self.current_frame = None
            
            self.circle_label = tk.Label(self.gif_frame, bg='black')
            self.circle_label.pack(pady=20)
            
            self.circle_label.bind('<Button-1>', self.show_chat_window)
            
            self.animate(0)
            
        except Exception as e:
            print(f"Error loading gif: {e}")
            self.circle_label = tk.Label(
                self.gif_frame,
                text="○",
                font=("Arial", 100),
                fg="purple",
                bg="black"
            )
            self.circle_label.pack(pady=20)
            self.circle_label.bind('<Button-1>', self.show_chat_window)

    def load_frames(self, gif_path, width, height):
        frames = []
        img = Image.open(gif_path)
        try:
            while True:
                current_frame = img.copy()
                current_frame = current_frame.resize((width, height), Image.Resampling.LANCZOS)
                frames.append(ImageTk.PhotoImage(current_frame))
                img.seek(len(frames))
        except EOFError:
            pass
        return frames

    def animate(self, frame_num):
        if self.frames:
            frame = self.frames[frame_num]
            self.circle_label.configure(image=frame)
            self.current_frame = frame
            next_frame = (frame_num + 1) % len(self.frames)
            self.after(50, self.animate, next_frame)

    def show_chat_window(self, event):
        """Show the preloaded chat window"""
        if not TRANSFORMERS_AVAILABLE:
            messagebox.showwarning("Feature Unavailable", 
                "Chat functionality unavailable.\nPlease install the transformers library.")
            return
            
        # Position the chat window relative to the main window
        x = self.winfo_x() + 50
        y = self.winfo_y() + 50
        self.chat_window.geometry(f"+{x}+{y}")
        
        # Show the window
        self.chat_window.deiconify()
        self.chat_window.lift()
        self.chat_window.focus_force()

        # Bind the close button to withdraw instead of destroy
        self.chat_window.protocol("WM_DELETE_WINDOW", self.hide_chat_window)

    def hide_chat_window(self):
        """Hide the chat window instead of destroying it"""
        self.chat_window.withdraw()

    def on_closing(self):
        """Proper cleanup when closing the application"""
        if hasattr(self, 'chat_window'):
            self.chat_window.destroy()
        self.quit()

def main():
    app = Cosmica()
    app.protocol("WM_DELETE_WINDOW", app.on_closing)
    app.mainloop()

if __name__ == "__main__":
    main()