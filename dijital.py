import tkinter as tk
from datetime import datetime
from jdatetime import datetime as jdatetime
import pytz

class DigitalClock:
    def __init__(self):
        # Create main window
        self.window = tk.Tk()
        self.window.title('Digital Clock')
        self.window.geometry('900x450')
        self.window.configure(bg='black')
        
        # Create a container frame
        self.container = tk.Frame(self.window, bg='black')
        self.container.pack(expand=True, fill='both', padx=20, pady=20)
        
        # Configure grid for 2x2 layout
        self.container.grid_columnconfigure(0, weight=1)
        self.container.grid_columnconfigure(1, weight=1)
        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_rowconfigure(1, weight=1)
        
        # USA Time (Eastern) - Top Left
        self.usa_clock_title = tk.Label(self.container, text="USA Time - Eastern (12h)", 
                                        font=('Arial', 14), fg='white', bg='black')
        self.usa_clock_title.grid(row=0, column=0, pady=(0, 5))
        
        # Iran Time - Top Right
        self.iran_clock_title = tk.Label(self.container, text="Iran Time (24h)", 
                                         font=('Arial', 14), fg='white', bg='black')
        self.iran_clock_title.grid(row=0, column=1, pady=(0, 5))
        
        # USA Clock (12-hour with AM/PM)
        self.usa_clock = tk.Label(self.container, font=('Arial', 40, 'bold'), 
                                  fg='#00ff00', bg='black')
        self.usa_clock.grid(row=1, column=0, padx=10, pady=10)
        
        # Iran Clock (24-hour)
        self.iran_clock = tk.Label(self.container, font=('Arial', 40, 'bold'), 
                                   fg='#00ff00', bg='black')
        self.iran_clock.grid(row=1, column=1, padx=10, pady=10)
        
        # Gregorian Date - Bottom Left (for USA)
        self.gregorian_label = tk.Label(self.container, text="Gregorian Date (USA)", 
                                        font=('Arial', 14), fg='white', bg='black')
        self.gregorian_label.grid(row=2, column=0, pady=(10, 5))
        
        # Shamsi Date - Bottom Right (for Iran)
        self.shamsi_label = tk.Label(self.container, text="Shamsi Date (Iran)", 
                                     font=('Arial', 14), fg='white', bg='black')
        self.shamsi_label.grid(row=2, column=1, pady=(10, 5))
        
        # Gregorian date label
        self.gregorian_date = tk.Label(self.container, font=('Arial', 16), 
                                       fg='#ffff00', bg='black')
        self.gregorian_date.grid(row=3, column=0, padx=10, pady=5)
        
        # Shamsi date label
        self.shamsi_date = tk.Label(self.container, font=('Arial', 16), 
                                    fg='#ffff00', bg='black')
        self.shamsi_date.grid(row=3, column=1, padx=10, pady=5)
        
        # Start updating
        self.update_time()
    
    def update_time(self):
        # USA Time (Eastern) - 12-hour format with AM/PM
        usa_tz = pytz.timezone('America/New_York')
        usa_time = datetime.now(usa_tz)
        self.usa_clock.config(text=usa_time.strftime('%I:%M:%S %p'))
        
        # Iran Time - 24-hour format
        iran_tz = pytz.timezone('Asia/Tehran')
        iran_time = datetime.now(iran_tz)
        self.iran_clock.config(text=iran_time.strftime('%H:%M:%S'))
        
        # Gregorian Date with month name (USA date)
        gregorian_month = usa_time.strftime('%B')
        self.gregorian_date.config(text=f"{usa_time.strftime('%Y-%m-%d')}\n{gregorian_month}")
        
        # Shamsi Date with month name (Iran date)
        shamsi_date = jdatetime.now()
        shamsi_month_names = [
            'Farvardin', 'Ordibehesht', 'Khordad', 'Tir','Mordad', 'Shahrivar', 'Mehr', 'Aban', 
            'Azar', 'Dey', 'Bahman', 'Esfand'
        ]
        shamsi_month = shamsi_month_names[shamsi_date.month - 1]
        self.shamsi_date.config(text=f"{shamsi_date.strftime('%Y-%m-%d')}\n{shamsi_month}")
        
        # Update every second
        self.window.after(1000, self.update_time)
    
    def run(self):
        self.window.mainloop()

if __name__ == "__main__":
    clock = DigitalClock()
    clock.run()