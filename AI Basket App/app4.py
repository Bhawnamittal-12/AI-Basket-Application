import cv2
from ultralytics import YOLO
import qrcode
import numpy as np
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import time
class EnhancedBasketUI:
    def __init__(self, root):
        self.root = root
        self.root.title("AI Smart Shopping Basket")
        self.root.geometry("1300x800")
        self.root.configure(bg="#f0f2f5")
        
        # Modern color scheme
        self.COLORS = {
            "primary": "#4a6baf",
            "secondary": "#6c757d",
            "success": "#28a745",
            "danger": "#dc3545",
            "light": "#f8f9fa",
            "dark": "#343a40"
        }
        
        # Enhanced product database with more items
        self.PRODUCTS = {
            "apple": {"price": 15, "color": "#FF5252", "count": 0, "display_name": "Apple"},
            "banana": {"price": 10, "color": "#FFD740", "count": 0, "display_name": "Banana"},
            "bottle": {"price": 50, "color": "#4CAF50", "count": 0, "display_name": "Water Bottle"},
            "cup": {"price": 30, "color": "#2196F3", "count": 0, "display_name": "Coffee Cup"},
            "scissors": {"price": 45, "color": "#9C27B0", "count": 0, "display_name": "Scissors"},
            "chips": {"price": 20, "color": "#FF9800", "count": 0, "display_name": "Chips Packet"},
            "book": {"price": 120, "color": "#795548", "count": 0, "display_name": "Book"},
            "mouse": {"price": 250, "color": "#607D8B", "count": 0, "display_name": "Computer Mouse"},
            "keyboard": {"price": 400, "color": "#009688", "count": 0, "display_name": "Keyboard"},
            "cell phone": {"price": 15000, "color": "#E91E63", "count": 0, "display_name": "Smartphone"}
        }
        
        # Setup UI
        self.setup_camera_view()
        self.setup_control_panel()
        self.setup_receipt_panel()
        
        # Load YOLO model
        self.model = YOLO("yolov8n.pt")
        self.cap = cv2.VideoCapture(0)
        self.running = True
        self.update_camera()
    
    def setup_camera_view(self):
        """Set up the camera display frame"""
        self.camera_frame = ttk.LabelFrame(
            self.root, 
            text=" Live Camera Feed ", 
            padding=10,
            style="Primary.TLabelframe"
        )
        self.camera_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        self.video_label = tk.Label(self.camera_frame, bg=self.COLORS["dark"])
        self.video_label.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
    
    def setup_control_panel(self):
        """Set up the control panel"""
        control_frame = ttk.LabelFrame(
            self.root, 
            text=" Control Panel ", 
            padding=15,
            style="Primary.TLabelframe"
        )
        control_frame.pack(side=tk.RIGHT, fill=tk.Y, padx=10, pady=10)
        
        # Product display
        style = ttk.Style()
        style.configure("Treeview.Heading", font=('Helvetica', 10, 'bold'))
        
        self.product_tree = ttk.Treeview(
            control_frame, 
            columns=("price", "count"), 
            show="headings",
            height=12,
            style="Custom.Treeview"
        )
        self.product_tree.heading("#0", text="Product", anchor=tk.W)
        self.product_tree.heading("price", text="Price (₹)", anchor=tk.CENTER)
        self.product_tree.heading("count", text="Count", anchor=tk.CENTER)
        self.product_tree.column("#0", width=150, anchor=tk.W)
        self.product_tree.column("price", width=80, anchor=tk.CENTER)
        self.product_tree.column("count", width=80, anchor=tk.CENTER)
        self.product_tree.pack(fill=tk.X, pady=5)
        
        # Total display
        total_frame = tk.Frame(control_frame, bg=self.COLORS["primary"], padx=10, pady=5)
        total_frame.pack(fill=tk.X, pady=10)
        self.total_label = tk.Label(
            total_frame, 
            text="TOTAL: ₹0", 
            font=("Helvetica", 14, "bold"),
            bg=self.COLORS["primary"],
            fg="white"
        )
        self.total_label.pack()
        
        # Buttons
        ttk.Button(
            control_frame, 
            text="🔄 Generate QR", 
            command=self.generate_qr,
            style="Accent.TButton"
        ).pack(fill=tk.X, pady=5)
        
        ttk.Button(
            control_frame, 
            text="🧾 Print Receipt", 
            command=self.print_receipt,
            style="Accent.TButton"
        ).pack(fill=tk.X, pady=5)
        
        ttk.Button(
            control_frame, 
            text="🗑️ Reset Basket", 
            command=self.reset_basket,
            style="Danger.TButton"
        ).pack(fill=tk.X, pady=5)
        
        # Stats
        stats_frame = tk.Frame(control_frame, bg=self.COLORS["light"], padx=10, pady=5)
        stats_frame.pack(fill=tk.X, pady=10)
        self.stats_label = tk.Label(
            stats_frame, 
            text="Detected: 0 items", 
            font=("Helvetica", 10),
            bg=self.COLORS["light"]
        )
        self.stats_label.pack()
    
    def setup_receipt_panel(self):
        """Set up the enhanced receipt panel"""
        self.receipt_frame = ttk.LabelFrame(
            self.root, 
            text=" Detailed Receipt ", 
            padding=15,
            style="Primary.TLabelframe"
        )
        self.receipt_frame.pack(side=tk.BOTTOM, fill=tk.BOTH, padx=10, pady=10)
        
        # Create scrollable receipt
        scrollbar = ttk.Scrollbar(self.receipt_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.receipt_text = tk.Text(
            self.receipt_frame, 
            height=12, 
            font=("Courier New", 11),
            yscrollcommand=scrollbar.set,
            padx=10,
            pady=10,
            bg="#ffffff",
            fg="#333333"
        )
        self.receipt_text.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.receipt_text.yview)
        
        # Configure tags for colored text
        self.receipt_text.tag_config("header", foreground="#4a6baf", font=("Courier New", 12, "bold"))
        self.receipt_text.tag_config("item", foreground="#333333")
        self.receipt_text.tag_config("total", foreground="#d32f2f", font=("Courier New", 12, "bold"))
        self.receipt_text.tag_config("footer", foreground="#6c757d")
        
        self.update_receipt()
    
    def update_camera(self):
        """Update the camera feed"""
        if not self.running:
            return
            
        ret, frame = self.cap.read()
        if ret:
            # Detect objects
            results = self.model(frame)
            detected_items = []
            
            for box in results[0].boxes:
                class_id = int(box.cls)
                label = self.model.names[class_id]
                
                if label in self.PRODUCTS:
                    detected_items.append(label)
                    # Draw bounding box
                    x1, y1, x2, y2 = map(int, box.xyxy[0])
                    cv2.rectangle(frame, (x1, y1), (x2, y2), 
                                self.hex_to_rgb(self.PRODUCTS[label]["color"]), 2)
                    cv2.putText(frame, f"{self.PRODUCTS[label]['display_name']} ₹{self.PRODUCTS[label]['price']}", 
                               (x1, y1-10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, 
                               self.hex_to_rgb(self.PRODUCTS[label]["color"]), 2)
            
            # Update counts
            self.update_counts(detected_items)
            
            # Display frame
            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame)
            imgtk = ImageTk.PhotoImage(image=img)
            self.video_label.imgtk = imgtk
            self.video_label.configure(image=imgtk)
            
            # Update stats
            self.stats_label.config(text=f"Detected: {len(detected_items)} items")
        
        self.root.after(10, self.update_camera)
    
    def update_counts(self, detected_items):
        """Update product counts based on detection"""
        # Reset counts
        for product in self.PRODUCTS:
            self.PRODUCTS[product]["count"] = 0
        
        # Update with current detection
        for item in detected_items:
            if item in self.PRODUCTS:
                self.PRODUCTS[item]["count"] += 1
        
        # Update UI
        self.update_product_tree()
        self.update_total()
        self.update_receipt()
    
    def update_product_tree(self):
        """Update the product tree view"""
        for item in self.product_tree.get_children():
            self.product_tree.delete(item)
            
        for product, data in self.PRODUCTS.items():
            if data["count"] > 0:
                self.product_tree.insert("", "end", text=data["display_name"], 
                                      values=(f"₹{data['price']}", data["count"]))
    
    def update_total(self):
        """Calculate and update total"""
        total = sum(data["price"] * data["count"] for data in self.PRODUCTS.values())
        self.total_label.config(text=f"TOTAL: ₹{total}")
        return total
    
    def update_receipt(self):
        """Update the receipt display with enhanced formatting"""
        self.receipt_text.config(state=tk.NORMAL)
        self.receipt_text.delete(1.0, tk.END)
        
        # Header
        self.receipt_text.insert(tk.END, "=== SWIFTSHOP RECEIPT ===\n", "header")
        self.receipt_text.insert(tk.END, f"Date: {time.strftime('%d/%m/%Y %H:%M:%S')}\n", "footer")
        self.receipt_text.insert(tk.END, "-"*40 + "\n", "footer")
        
        # Items
        for product, data in self.PRODUCTS.items():
            if data["count"] > 0:
                line = f"{data['display_name'].ljust(20)} x{data['count']}".ljust(30)
                line += f"₹{data['price'] * data['count']}\n"
                self.receipt_text.insert(tk.END, line, "item")
        
        # Footer
        self.receipt_text.insert(tk.END, "-"*40 + "\n", "footer")
        total = self.update_total()
        self.receipt_text.insert(tk.END, f"TOTAL".ljust(30) + f"₹{total}\n", "total")
        self.receipt_text.insert(tk.END, "="*40 + "\n", "header")
        self.receipt_text.insert(tk.END, "Thank you for shopping with us!\n", "footer")
        self.receipt_text.insert(tk.END, "Scan QR code to make payment\n", "footer")
        
        self.receipt_text.config(state=tk.DISABLED)
        self.receipt_text.see(tk.END)
    
    def generate_qr(self):
        """Generate payment QR code"""
        total = self.update_total()
        if total > 0:
            # Create payment link
            upi_id = "8076747293@ptsbi"
            payment_link = f"upi://pay?pa={upi_id}&pn=AI_Basket_Bill&am={total}&cu=INR"
            
            # Generate QR
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(payment_link)
            qr.make(fit=True)
            qr_img = qr.make_image(fill_color="black", back_color="white")
            
            # Show in new window
            qr_window = tk.Toplevel(self.root)
            qr_window.title("Scan to Pay")
            qr_window.geometry("300x400")
            
            # Center the window
            window_width = qr_window.winfo_reqwidth()
            window_height = qr_window.winfo_reqheight()
            position_right = int(qr_window.winfo_screenwidth()/2 - window_width/2)
            position_down = int(qr_window.winfo_screenheight()/2 - window_height/2)
            qr_window.geometry(f"+{position_right}+{position_down}")
            
            tk.Label(
                qr_window, 
                text=f"Total: ₹{total}", 
                font=("Helvetica", 12, "bold"),
                pady=10
            ).pack()
            
            img_tk = ImageTk.PhotoImage(qr_img)
            tk.Label(qr_window, image=img_tk).pack(pady=10)
            
            tk.Label(
                qr_window, 
                text="Scan to pay via UPI",
                font=("Helvetica", 10),
                pady=10
            ).pack()
            
            qr_window.mainloop()
        else:
            messagebox.showwarning("Empty Basket", "No items detected to generate payment!")
    
    def print_receipt(self):
        """Print receipt (simulated)"""
        total = self.update_total()
        if total > 0:
            messagebox.showinfo("Receipt Printed", "Receipt has been generated!")
        else:
            messagebox.showwarning("Empty Basket", "No items to print receipt!")
    
    def reset_basket(self):
        """Reset all counts"""
        for product in self.PRODUCTS:
            self.PRODUCTS[product]["count"] = 0
        self.update_product_tree()
        self.update_total()
        self.update_receipt()
    
    def hex_to_rgb(self, hex_color):
        """Convert hex color to RGB tuple"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    def on_closing(self):
        """Handle window closing"""
        self.running = False
        self.cap.release()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    
    # Configure styles
    style = ttk.Style()
    style.theme_use('clam')
    
    # Custom styles
    style.configure("Primary.TLabelframe", 
                   background="#f0f2f5",
                   bordercolor="#4a6baf",
                   relief=tk.RAISED,
                   font=('Helvetica', 10, 'bold'))
    
    style.configure("Primary.TLabelframe.Label", 
                   foreground="#4a6baf",
                   font=('Helvetica', 10, 'bold'))
    
    style.configure("Accent.TButton",
                   foreground="white",
                   background="#4a6baf",
                   font=('Helvetica', 10, 'bold'),
                   padding=6,
                   relief=tk.RAISED)
    
    style.map("Accent.TButton",
              background=[('active', '#3a5a9f')])
    
    style.configure("Danger.TButton",
                   foreground="white",
                   background="#dc3545",
                   font=('Helvetica', 10, 'bold'),
                   padding=6)
    
    style.map("Danger.TButton",
              background=[('active', '#c82333')])
    
    style.configure("Custom.Treeview",
                   rowheight=25,
                   font=('Helvetica', 10))
    
    style.map("Custom.Treeview",
              background=[('selected', '#4a6baf')])
    
    app = EnhancedBasketUI(root)
    root.protocol("WM_DELETE_WINDOW", app.on_closing)
    root.mainloop()
