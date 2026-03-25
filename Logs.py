import customtkinter as ctk
import cloudscraper
import re
from bs4 import BeautifulSoup
import threading
import time
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime

# Initial Configs
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("green")

class PriceTrackerApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        # Main Window Configs
        self.title("Price Tracker")
        self.geometry("650x600") 

        # Main Grid config
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1)

        # Title
        self.title_label = ctk.CTkLabel(self, text="Price Tracker", font=("Roboto Thin", 32))
        self.title_label.grid(row=0, column=0, pady=(20, 10), sticky="ew")

        # Input Frame
        self.input_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.input_frame.grid(row=1, column=0, padx=20, pady=5, sticky="ew")

        # URL Input
        self.url_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Paste product URL here...", width=350)
        self.url_entry.grid(row=0, column=0, padx=(0, 10), sticky="ew")

        # Time Input (Minutes)
        self.time_entry = ctk.CTkEntry(self.input_frame, placeholder_text="Min", width=60)
        self.time_entry.grid(row=0, column=1, padx=(0, 10))
        self.time_entry.insert(0, "1")

        # Start/Stop Button
        self.start_button = ctk.CTkButton(self.input_frame, text="START", command=self.start_tracking, width=80, fg_color="#2CC985", hover_color="#25A970", text_color="black", font=("Roboto", 12, "bold"))
        self.start_button.grid(row=0, column=2)

        self.input_frame.grid_columnconfigure(0, weight=1)

        # Status Label
        self.status_label = ctk.CTkLabel(self, text="Waiting for URL...", text_color="gray", font=("Roboto", 14))
        self.status_label.grid(row=2, column=0, pady=(10, 5))

        # Data Control
        self.price_data = [] 
        self.time_data = []  
        self.is_running = False
        self.interval_seconds = 60
        self.current_url = ""

        self.setup_chart()

    def setup_chart(self):
        # Create dark themed figures
        self.fig = Figure(figsize=(5, 3), dpi=100)
        self.fig.patch.set_facecolor('#242424') 
        
        self.ax = self.fig.add_subplot(111)
        self.ax.set_facecolor('#242424') 
        
        # Style
        self.ax.spines['bottom'].set_color('#555555')
        self.ax.spines['left'].set_color('#555555')
        self.ax.spines['top'].set_color('none')
        self.ax.spines['right'].set_color('none')
        self.ax.tick_params(axis='x', colors='gray', rotation=45, labelsize=8)
        self.ax.tick_params(axis='y', colors='gray', labelsize=8)
        
        # Connect Matplotlib graph to Tkinter
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.canvas.draw()
        self.canvas.get_tk_widget().grid(row=3, column=0, padx=20, pady=(10, 20), sticky="nsew")

    def clean_price_br(self, val_str):
        if not val_str: return None
        try:
            # 1. Remove Currency (R$), spaces and invisible characters
            cleaned = val_str.replace('R$', '').strip().replace('\xa0', '')
            # 2. Remove thousands separator (dot)
            cleaned = cleaned.replace('.', '')
            # 3. Replace decimal comma with dot (Python Format)
            cleaned = cleaned.replace(',', '.')
            # 4. Remove any remaining non-digit/non-dot characters
            cleaned = re.sub(r'[^\d.]', '', cleaned)
            
            return float(cleaned)
        except ValueError:
            print(f"Error converting value: {val_str}")
            return None

    def get_price(self, url):
        scraper = cloudscraper.create_scraper()
        try:
            # --- ANTI-CACHE TECHNIQUE ---
            timestamp = int(time.time())
            separator = "&" if "?" in url else "?"
            url_final = f"{url}{separator}_={timestamp}"
            
            print(f"Accessing: {url_final}") 

            response = scraper.get(url_final, timeout=15)
            if response.status_code == 200:
                soup = BeautifulSoup(response.text, 'html.parser')
                
                val_str = ""

                # --- STRATEGY 1: Visual Search (Priority) ---
                # Looks for Brazilian pattern: R$ digits, two decimals
                price_element = soup.find(string=re.compile(r'R\$\s*[\d.]+,[\d]{2}'))
                
                if price_element:
                     val_str = price_element.parent.get_text()
                     print(f"Price found via Visual Regex: {val_str}") 
                else:
                    # --- STRATEGY 2: Meta Tags (Fallback) ---
                    print("Visual regex failed, trying meta tags...")
                    meta = soup.find("meta", property="product:price:amount") or \
                           soup.find("meta", property="og:price:amount")
                    
                    if meta:
                        val_str = meta['content']
                        print(f"Price found via Meta Tag: {val_str}")

                return self.clean_price_br(val_str)

        except Exception as e:
            print(f"Connection error: {e}")
            return None
        return None

    def update_graph(self):
        self.ax.clear() 
        # Plot neon green line
        self.ax.plot(self.time_data, self.price_data, color='#2CC985', marker='o', linestyle='-', linewidth=2, markersize=6, mfc='#1e1e1e')
        
        # Add subtle grid
        self.ax.grid(True, color='#404040', linestyle='--', alpha=0.5)
        self.ax.set_facecolor('#242424') 
        
        if self.time_data:
            # Show limited X-axis labels to avoid clutter
            idx_to_show = list(range(0, len(self.time_data), max(1, len(self.time_data)//5)))
            if len(self.time_data)-1 not in idx_to_show: idx_to_show.append(len(self.time_data)-1)
            
            labels_x = [self.time_data[i] for i in idx_to_show]
            self.ax.set_xticks(idx_to_show)
            self.ax.set_xticklabels(labels_x, rotation=45, ha='right', color='gray')
            
            # Format Y-axis to show Currency
            self.ax.yaxis.set_major_formatter('R${x:1.2f}')

        self.canvas.draw()

    def track_loop(self):
        while self.is_running:
            print("Starting new search...")
            self.status_label.configure(text="Fetching current price...", text_color="yellow")
            
            price = self.get_price(self.current_url)
            current_time = datetime.now().strftime("%H:%M")

            if price is not None and price > 0:
                # Update label on main thread
                self.after(0, lambda p=price: self.status_label.configure(text=f"Current Price Detected: R$ {p:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), text_color="#2CC985"))
                
                self.price_data.append(price)
                self.time_data.append(current_time)

                # Keep only last 15 points
                if len(self.price_data) > 15:
                    self.price_data.pop(0)
                    self.time_data.pop(0)

                self.after(0, self.update_graph)
            else:
                 self.after(0, lambda: self.status_label.configure(text="Error: Could not identify price.", text_color="#C92C2C"))

            # Wait for user defined interval
            print(f"Waiting {self.interval_seconds} seconds...")
            counter = 0
            while counter < self.interval_seconds and self.is_running:
                time.sleep(1)
                counter += 1

    def start_tracking(self):
        if not self.is_running:
            # --- START ---
            url = self.url_entry.get().strip()
            time_val = self.time_entry.get().strip()

            if not url:
                self.status_label.configure(text="Error: Enter a valid URL.", text_color="#C92C2C")
                return
            if not time_val.isdigit() or int(time_val) < 1:
                 self.status_label.configure(text="Error: Invalid minutes.", text_color="#C92C2C")
                 self.time_entry.delete(0, 'end')
                 self.time_entry.insert(0, "1")
                 return

            self.current_url = url
            self.interval_seconds = int(time_val) * 60
            self.is_running = True
            
            # Update UI state
            self.start_button.configure(text="STOP", fg_color="#C92C2C", hover_color="#992222")
            self.url_entry.configure(state="disabled")
            self.time_entry.configure(state="disabled")
            
            # Reset data if it's a new session or previous failed
            if len(self.price_data) > 0 and self.price_data[-1] == 0: 
                self.price_data = []
                self.time_data = []
                self.update_graph()
            
            # Start background thread
            thread = threading.Thread(target=self.track_loop)
            thread.daemon = True 
            thread.start()
        else:
            # --- STOP ---
            self.is_running = False
            self.start_button.configure(text="START", fg_color="#2CC985", hover_color="#25A970")
            self.url_entry.configure(state="normal")
            self.time_entry.configure(state="normal")
            self.status_label.configure(text="Monitoring paused.", text_color="gray")

if __name__ == "__main__":
    app = PriceTrackerApp()
    app.mainloop()