import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from PIL import Image, ImageTk, ImageOps, ImageDraw
from itertools import cycle
from transformers import TFAutoModelForSeq2SeqLM, AutoTokenizer
import io
from datetime import datetime


class ModernChatbotAssistant:
    def __init__(self, root, gif_path):
        self.root = root
        self.root.title(" COSMICA AI ")
        self.root.geometry("800x1000")

        # Define color scheme
        self.colors = {
            'bg': '#FFFFFF',
            'user_bubble': '#1E90FF',
            'ai_bubble': 'black',
            'text': 'white',
            'button_bg': '#000000',
            'button_fg': '#000000',
            'input_bg': '#2a2a2a',
            'shadow': '#151515',
            'user_input':'black'
        }

        # Set background for root
        self.root.configure(bg=self.colors['bg'])

        # Load and prepare GIF
        try:
            self.gif = Image.open(gif_path)
            self.gif_frames = []
            self.frame_durations = []

            while True:
                duration = self.gif.info.get('duration', 100)
                self.frame_durations.append(duration)
                frame = self.gif.convert('RGBA')
                self.gif_frames.append(frame)
                self.gif.seek(len(self.gif_frames))
        except EOFError:
            pass
        except Exception as e:
            messagebox.showerror("GIF Load Error", f"Could not load GIF: {e}")
            self.gif_frames = [self.create_default_gif()]
            self.frame_durations = [100]

        self.frame_cycle = cycle(self.gif_frames)
        self.duration_cycle = cycle(self.frame_durations)

        # Load model
        try:
            model_name = 'google/flan-t5-base'
            self.model = TFAutoModelForSeq2SeqLM.from_pretrained(model_name)
            self.tokenizer = AutoTokenizer.from_pretrained(model_name, use_fast=True)
        except Exception as e:
            messagebox.showerror("Model Load Error", f"Could not load model: {e}")
            self.model = None
            self.tokenizer = None

        # Configure styles
        self.setup_styles()

        # Create and setup UI
        self.setup_ui()

        # Start GIF animation
        self.animate_gif()

    def setup_styles(self):
        self.style = ttk.Style()
        self.style.configure(
            "Custom.TButton",
            padding=10,
            relief="flat",
            background=self.colors['button_bg'],
            foreground=self.colors['button_fg']
        )
        self.style.configure("TFrame", background=self.colors['bg'])
        self.style.configure("TLabel", background=self.colors['bg'], foreground=self.colors['text'])

    def setup_ui(self):
        # Main container
        self.main_frame = ttk.Frame(self.root, style="TFrame")
        self.main_frame.pack(fill='both', expand=True)

        # Header with GIF
        self.setup_header()

        # Chat area
        self.setup_chat_area()

        # Input area
        self.setup_input_area()

        # Add welcome message
        self.add_ai_message("Hello! I'm Cosmica AI. How can I help you today?")

    def setup_header(self):
        self.header_frame = ttk.Frame(self.main_frame, style="TFrame")
        self.header_frame.pack(fill='x', pady=10)

        # GIF orb canvas
        self.orb_canvas = tk.Canvas(
            self.header_frame,
            width=80,
            height=100,
            highlightthickness=0,
            bg=self.colors['bg']
        )
        self.orb_canvas.pack(side='left', padx=8)

        # Title
        self.title_label = ttk.Label(
            self.header_frame,
            text="COSMICA AI",
            font=("Helvetica", 16, "bold"),
            foreground=self.colors['text']
        )
        self.title_label.pack(side='left', padx=8)

    def setup_chat_area(self):
        # Create chat container with custom background
        self.chat_container = tk.Frame(
            self.main_frame,
            bg=self.colors['bg']
        )
        self.chat_container.pack(fill='both', expand=True, padx=10, pady=5)

        # Create canvas and scrollable frame for messages
        self.chat_canvas = tk.Canvas(
            self.chat_container,
            bg=self.colors['bg'],
            highlightthickness=0
        )
        self.scrollbar = ttk.Scrollbar(
            self.chat_container,
            orient="vertical",
            command=self.chat_canvas.yview
        )
        self.message_frame = tk.Frame(
            self.chat_canvas,
            bg=self.colors['bg']
        )

        # Configure scrolling
        self.chat_canvas.configure(yscrollcommand=self.scrollbar.set)
        self.scrollbar.pack(side="right", fill="y")
        self.chat_canvas.pack(side="left", fill="both", expand=True)

        # Create window for messages
        self.canvas_frame = self.chat_canvas.create_window(
            (0, 0),
            window=self.message_frame,
            anchor="nw",
            width=self.chat_canvas.winfo_reqwidth()
        )

        # Configure canvas scrolling
        self.message_frame.bind("<Configure>", self.on_frame_configure)
        self.chat_canvas.bind("<Configure>", self.on_canvas_configure)

        # Bind mouse wheel
        self.chat_canvas.bind_all("<MouseWheel>", self.on_mousewheel)

    def setup_input_area(self):
        # Input container
        self.input_container = tk.Frame(
            self.main_frame,
            bg=self.colors['bg'],
            pady=10
        )
        self.input_container.pack(fill='x', side='bottom', padx=10)

        # Text input
        self.text_input = tk.Text(
            self.input_container,
            height=2,
            bg=self.colors['user_input'],
            fg=self.colors['text'],
            insertbackground=self.colors['text'],
            relief='flat',
            font=("Space Mono", 11),
            wrap='word'
        )
        self.text_input.pack(side='left', fill='x', expand=True, padx=(0, 10))

        # Send button
        self.send_button = ttk.Button(
            self.input_container,
            text="Send",
            style="Custom.TButton",
            command=self.send_message
        )
        self.send_button.pack(side='right')

        # Bind Enter key to send message
        self.text_input.bind("<Return>", self.handle_return)
        self.text_input.bind("<Shift-Return>", self.handle_shift_return)

    def handle_return(self, event):
        """Handle Enter key press"""
        if not event.state & 0x1:  # Shift is not pressed
            self.send_message()
            return "break"

    def handle_shift_return(self, event):
        """Handle Shift+Enter key press"""
        return None  # Allow default behavior (new line)

    def add_message_bubble(self, message, is_user=True):
        # Create message frame
        message_frame = tk.Frame(
            self.message_frame,
            bg=self.colors['bg'],
            pady=5
        )
        message_frame.pack(fill='x', padx=10)

        # Create bubble with rounded corners using custom frame
        bubble_frame = tk.Frame(
            message_frame,
            bg=self.colors['user_bubble'] if is_user else self.colors['ai_bubble'],
            pady=8,
            padx=12,
            highlightbackground=self.colors['user_bubble'] if is_user else self.colors['ai_bubble'],
            highlightcolor=self.colors['user_bubble'] if is_user else self.colors['ai_bubble'],
            highlightthickness=1,
            bd=0
        )
        bubble_frame.pack(side='right' if is_user else 'left', fill='x', padx=5)

        # Add message text
        message_label = tk.Label(
            bubble_frame,
            text=message,
            wraplength=350,
            justify='left',
            bg=bubble_frame['bg'],
            fg=self.colors['text'],
            font=("Space Mono", 11)
        )
        message_label.pack()

        # Scroll to bottom
        self.chat_canvas.update_idletasks()
        self.chat_canvas.yview_moveto(1.0)

    def add_user_message(self, message):
        self.add_message_bubble(message, is_user=True)

    def add_ai_message(self, message):
        self.add_message_bubble(message, is_user=False)

    def send_message(self):
        message = self.text_input.get("1.0", tk.END).strip()
        if not message:
            return

        # Clear input
        self.text_input.delete("1.0", tk.END)

        # Add user message
        self.add_user_message(message)

        # Process and add AI response
        self.process_message(message)

    def process_message(self, message):
        if not self.model or not self.tokenizer:
            self.add_ai_message("Sorry, I'm having trouble connecting to my model. Please try again later.")
            return

        try:
            # Generate response
            inputs = self.tokenizer(message, return_tensors='tf')
            output = self.model.generate(
                inputs["input_ids"],
                max_length=150,
                min_length=25,
                num_beams=2,
                early_stopping=True,
                no_repeat_ngram_size=2
            )

            response = self.tokenizer.decode(output[0], skip_special_tokens=True)
            self.add_ai_message(response)

        except Exception as e:
            self.add_ai_message("I apologize, but I encountered an error processing your message. Please try again.")

    def on_frame_configure(self, event=None):
        self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all"))

    def on_canvas_configure(self, event):
        width = event.width - 4
        self.chat_canvas.itemconfig(self.canvas_frame, width=width)

    def on_mousewheel(self, event):
        self.chat_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def create_default_gif(self):
        img = Image.new('RGBA', (50, 50), (0, 0, 0, 255))
        draw = ImageDraw.Draw(img)
        draw.ellipse([5, 5, 45, 45], fill=(100, 100, 255, 255))
        return img

    def create_circular_mask(self, image, size):
        mask = Image.new('L', size, 0)
        draw = ImageDraw.Draw(mask)
        draw.ellipse([0, 0, size[0] - 1, size[1] - 1], fill=255)
        resized_image = ImageOps.fit(image, size, centering=(0.5, 0.5))
        result = resized_image.copy()
        result.putalpha(mask)
        return result

    def animate_gif(self):
        try:
            frame = next(self.frame_cycle)
            duration = next(self.duration_cycle)

            orb_frame = self.create_circular_mask(frame, (70, 70))
            orb_photo = ImageTk.PhotoImage(image=orb_frame)

            self.orb_canvas.delete("all")
            self.orb_canvas.create_image(40,50, image=orb_photo)

            self.orb_canvas.image = orb_photo

            self.root.after(duration, self.animate_gif)

        except Exception as e:
            print(f"Animation error: {e}")
            self.frame_cycle = cycle(self.gif_frames)
            self.duration_cycle = cycle(self.frame_durations)
            self.root.after(100, self.animate_gif)

    def __del__(self):
        if hasattr(self, 'gif'):
            self.gif.close()


def main():
    root = tk.Tk()
    app = ModernChatbotAssistant(root, 'your_gif.gif')
    root.mainloop()


if __name__ == "__main__":
    main()
