import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import os
import threading
from steganography import SimpleSteganography

class SteganographyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Simple File Steganography Tool")
        self.root.geometry("700x600")
        
        # Initialize variables
        self.cover_file = tk.StringVar()
        self.secret_file = tk.StringVar()
        self.output_file = tk.StringVar()
        self.output_dir = tk.StringVar(value=os.getcwd())
        
        self.setup_ui()
    
    def setup_ui(self):
        # Main frame
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Title
        title_label = ttk.Label(main_frame, text="Simple File Steganography Tool", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Description
        desc_label = ttk.Label(main_frame, 
                              text="Hide any file inside another file and extract both files later\n"
                                   "Uses reliable file concatenation method",
                              font=('Arial', 10), justify=tk.CENTER)
        desc_label.grid(row=1, column=0, columnspan=3, pady=(0, 20))
        
        # Operation selection
        op_frame = ttk.LabelFrame(main_frame, text="Operation", padding="10")
        op_frame.grid(row=2, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.op_var = tk.StringVar(value="encode")
        ttk.Radiobutton(op_frame, text="Hide File", 
                       variable=self.op_var, value="encode",
                       command=self.on_operation_change).grid(row=0, column=0, padx=(0, 20))
        ttk.Radiobutton(op_frame, text="Extract Files", 
                       variable=self.op_var, value="decode",
                       command=self.on_operation_change).grid(row=0, column=1)
        
        # Cover file selection
        cover_frame = ttk.LabelFrame(main_frame, text="Cover File", padding="10")
        cover_frame.grid(row=3, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(cover_frame, text="File:").grid(row=0, column=0, sticky=tk.W)
        ttk.Entry(cover_frame, textvariable=self.cover_file, width=50).grid(row=0, column=1, padx=(5, 5))
        ttk.Button(cover_frame, text="Browse", command=self.browse_cover_file).grid(row=0, column=2)
        
        # Secret file selection
        self.secret_frame = ttk.LabelFrame(main_frame, text="File to Hide", padding="10")
        self.secret_frame.grid(row=4, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(self.secret_frame, text="File:").grid(row=0, column=0, sticky=tk.W)
        ttk.Entry(self.secret_frame, textvariable=self.secret_file, width=50).grid(row=0, column=1, padx=(5, 5))
        ttk.Button(self.secret_frame, text="Browse", command=self.browse_secret_file).grid(row=0, column=2)
        
        # Output selection
        output_frame = ttk.LabelFrame(main_frame, text="Output", padding="10")
        output_frame.grid(row=5, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(output_frame, text="Location:").grid(row=0, column=0, sticky=tk.W)
        ttk.Entry(output_frame, textvariable=self.output_file, width=50).grid(row=0, column=1, padx=(5, 5))
        ttk.Button(output_frame, text="Browse", command=self.browse_output).grid(row=0, column=2)
        
        # File info
        self.info_frame = ttk.LabelFrame(main_frame, text="File Information", padding="10")
        self.info_frame.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(0, 10))
        
        self.info_text = tk.Text(self.info_frame, height=4, width=70, state=tk.DISABLED)
        self.info_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Scrollbar for info text
        info_scrollbar = ttk.Scrollbar(self.info_frame, orient="vertical", command=self.info_text.yview)
        info_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.info_text.configure(yscrollcommand=info_scrollbar.set)
        
        # Action buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=7, column=0, columnspan=3, pady=20)
        
        self.encode_button = ttk.Button(button_frame, text="Hide File", 
                                       command=self.start_encode)
        self.encode_button.grid(row=0, column=0, padx=(0, 10))
        
        self.decode_button = ttk.Button(button_frame, text="Extract Files", 
                                       command=self.start_decode)
        self.decode_button.grid(row=0, column=1, padx=(0, 10))
        
        ttk.Button(button_frame, text="Clear All", command=self.clear_all).grid(row=0, column=2)
        
        # Result display
        self.result_frame = ttk.LabelFrame(main_frame, text="Results", padding="10")
        self.result_frame.grid(row=8, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 10))
        
        self.result_text = tk.Text(self.result_frame, height=8, width=70, state=tk.DISABLED)
        self.result_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Scrollbar for result text
        result_scrollbar = ttk.Scrollbar(self.result_frame, orient="vertical", command=self.result_text.yview)
        result_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.result_text.configure(yscrollcommand=result_scrollbar.set)
        
        # Progress bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=9, column=0, columnspan=3, sticky=(tk.W, tk.E), pady=(10, 0))
        
        # Status label
        self.status_label = ttk.Label(main_frame, text="Ready")
        self.status_label.grid(row=10, column=0, columnspan=3, pady=(5, 0))
        
        # Configure grid weights
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(8, weight=1)
        
        self.on_operation_change()
    
    def on_operation_change(self):
        """Update UI when operation changes"""
        if self.op_var.get() == "encode":
            self.secret_frame.grid()
            self.encode_button.config(state=tk.NORMAL)
            self.decode_button.config(state=tk.DISABLED)
            self.output_file.set("")
            self.update_file_info()
            self.status_label.config(text="Ready to hide a file")
        else:
            self.secret_frame.grid_remove()
            self.encode_button.config(state=tk.DISABLED)
            self.decode_button.config(state=tk.NORMAL)
            self.output_file.set(self.output_dir.get())
            self.update_file_info()
            self.status_label.config(text="Ready to extract files")
    
    def browse_cover_file(self):
        """Browse for cover file"""
        if self.op_var.get() == "encode":
            filename = filedialog.askopenfilename(title="Select cover file")
        else:
            filename = filedialog.askopenfilename(title="Select encoded file")
            
        if filename:
            self.cover_file.set(filename)
            if self.op_var.get() == "encode":
                # Suggest output filename
                name, ext = os.path.splitext(filename)
                output_name = f"{name}_with_hidden{ext}"
                self.output_file.set(output_name)
            self.update_file_info()
    
    def browse_secret_file(self):
        """Browse for secret file to hide"""
        filename = filedialog.askopenfilename(title="Select file to hide")
        if filename:
            self.secret_file.set(filename)
            self.update_file_info()
    
    def browse_output(self):
        """Browse for output file or directory"""
        if self.op_var.get() == "encode":
            filename = filedialog.asksaveasfilename(title="Save encoded file as")
            if filename:
                self.output_file.set(filename)
        else:
            directory = filedialog.askdirectory(title="Select directory to extract files")
            if directory:
                self.output_dir.set(directory)
                self.output_file.set(directory)
    
    def update_file_info(self):
        """Update file information display"""
        self.info_text.config(state=tk.NORMAL)
        self.info_text.delete("1.0", tk.END)
        
        if self.op_var.get() == "encode":
            if self.cover_file.get():
                try:
                    size = os.path.getsize(self.cover_file.get())
                    self.info_text.insert(tk.END, f"Cover file: {os.path.basename(self.cover_file.get())} ({size:,} bytes)\n")
                except:
                    self.info_text.insert(tk.END, f"Cover file: {os.path.basename(self.cover_file.get())}\n")
            
            if self.secret_file.get():
                try:
                    size = os.path.getsize(self.secret_file.get())
                    self.info_text.insert(tk.END, f"File to hide: {os.path.basename(self.secret_file.get())} ({size:,} bytes)\n")
                except:
                    self.info_text.insert(tk.END, f"File to hide: {os.path.basename(self.secret_file.get())}\n")
            
            if self.cover_file.get() and self.secret_file.get():
                try:
                    cover_size = os.path.getsize(self.cover_file.get())
                    secret_size = os.path.getsize(self.secret_file.get())
                    total_size = cover_size + secret_size + 100  # Approximate overhead
                    self.info_text.insert(tk.END, f"Estimated output size: {total_size:,} bytes\n")
                except:
                    pass
        else:
            if self.cover_file.get():
                try:
                    size = os.path.getsize(self.cover_file.get())
                    self.info_text.insert(tk.END, f"Encoded file: {os.path.basename(self.cover_file.get())} ({size:,} bytes)\n")
                    self.info_text.insert(tk.END, "Will extract: Hidden file + Original cover file")
                except:
                    self.info_text.insert(tk.END, f"Encoded file: {os.path.basename(self.cover_file.get())}\n")
        
        self.info_text.config(state=tk.DISABLED)
    
    def start_encode(self):
        """Start encoding in a separate thread"""
        if not self.validate_encode():
            return
        
        thread = threading.Thread(target=self.encode_file)
        thread.daemon = True
        thread.start()
    
    def start_decode(self):
        """Start decoding in a separate thread"""
        if not self.validate_decode():
            return
        
        thread = threading.Thread(target=self.decode_file)
        thread.daemon = True
        thread.start()
    
    def validate_encode(self):
        """Validate inputs for encoding"""
        if not self.cover_file.get():
            messagebox.showerror("Error", "Please select a cover file")
            return False
        
        if not self.secret_file.get():
            messagebox.showerror("Error", "Please select a file to hide")
            return False
        
        if not self.output_file.get():
            messagebox.showerror("Error", "Please select an output file")
            return False
        
        if not os.path.exists(self.cover_file.get()):
            messagebox.showerror("Error", "Cover file does not exist")
            return False
        
        if not os.path.exists(self.secret_file.get()):
            messagebox.showerror("Error", "Secret file does not exist")
            return False
        
        return True
    
    def validate_decode(self):
        """Validate inputs for decoding"""
        if not self.cover_file.get():
            messagebox.showerror("Error", "Please select an encoded file")
            return False
        
        if not self.output_file.get():
            messagebox.showerror("Error", "Please select an output directory")
            return False
        
        if not os.path.exists(self.cover_file.get()):
            messagebox.showerror("Error", "Encoded file does not exist")
            return False
        
        if not os.path.isdir(self.output_file.get()):
            messagebox.showerror("Error", "Output directory does not exist")
            return False
        
        return True
    
    def encode_file(self):
        """Hide the secret file"""
        try:
            self.progress.start()
            self.disable_buttons()
            self.status_label.config(text="Hiding file...")
            
            success = SimpleSteganography.hide_file(
                self.cover_file.get(),
                self.secret_file.get(), 
                self.output_file.get()
            )
            
            if success:
                cover_size = os.path.getsize(self.cover_file.get())
                secret_size = os.path.getsize(self.secret_file.get())
                output_size = os.path.getsize(self.output_file.get())
                
                result_msg = (f"✓ File hidden successfully!\n\n"
                            f"Cover file: {os.path.basename(self.cover_file.get())} ({cover_size:,} bytes)\n"
                            f"Hidden file: {os.path.basename(self.secret_file.get())} ({secret_size:,} bytes)\n"
                            f"Output file: {self.output_file.get()} ({output_size:,} bytes)\n\n"
                            f"You can now distribute the output file. Use 'Extract Files' to recover both files.")
                self.show_result(result_msg)
                self.status_label.config(text="File hidden successfully!")
                
                # SUCCESS POPUP MESSAGE
                messagebox.showinfo(
                    "Encoding Complete", 
                    f"File successfully hidden!\n\n"
                    f"Output file: {os.path.basename(self.output_file.get())}\n"
                    f"Size: {output_size:,} bytes\n\n"
                    f"You can now share this file. Use 'Extract Files' to recover both original files."
                )
            
        except Exception as e:
            error_msg = f"✗ Failed to hide file: {str(e)}"
            messagebox.showerror("Error", error_msg)
            self.show_result(error_msg)
            self.status_label.config(text="Hiding failed")
        finally:
            self.progress.stop()
            self.enable_buttons()
    
    def decode_file(self):
        """Extract both files"""
        try:
            self.progress.start()
            self.disable_buttons()
            self.status_label.config(text="Extracting files...")
            
            secret_path, cover_path, message = SimpleSteganography.extract_file(
                self.cover_file.get(),
                self.output_file.get()
            )
            
            if secret_path and cover_path:
                secret_size = os.path.getsize(secret_path)
                cover_size = os.path.getsize(cover_path)
                secret_filename = os.path.basename(secret_path)
                cover_filename = os.path.basename(cover_path)
                
                result_msg = (f"✓ {message}\n\n"
                            f"Extracted files:\n"
                            f"• {secret_filename} ({secret_size:,} bytes)\n"
                            f"• {cover_filename} ({cover_size:,} bytes)\n\n"
                            f"Location: {self.output_file.get()}\n"
                            f"Both files have been successfully recovered!")
                self.show_result(result_msg)
                self.status_label.config(text="Files extracted successfully!")
                
                # SUCCESS POPUP MESSAGE
                messagebox.showinfo(
                    "Extraction Complete", 
                    f"Files successfully extracted!\n\n"
                    f"Extracted files:\n"
                    f"• {secret_filename} ({secret_size:,} bytes)\n"
                    f"• {cover_filename} ({cover_size:,} bytes)\n\n"
                    f"Location: {self.output_file.get()}"
                )
            else:
                error_msg = f"✗ {message}"
                self.show_result(error_msg)
                self.status_label.config(text="Extraction failed")
                
                # ERROR POPUP MESSAGE
                messagebox.showerror("Extraction Failed", message)
            
        except Exception as e:
            error_msg = f"✗ Extraction failed: {str(e)}"
            messagebox.showerror("Error", error_msg)
            self.show_result(error_msg)
            self.status_label.config(text="Extraction failed")
        finally:
            self.progress.stop()
            self.enable_buttons()
    
    def show_result(self, message):
        """Display result in the result text area"""
        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert("1.0", message)
        self.result_text.config(state=tk.DISABLED)
    
    def disable_buttons(self):
        """Disable buttons during processing"""
        self.encode_button.config(state=tk.DISABLED)
        self.decode_button.config(state=tk.DISABLED)
    
    def enable_buttons(self):
        """Enable buttons after processing"""
        self.on_operation_change()
    
    def clear_all(self):
        """Clear all inputs and results"""
        self.cover_file.set("")
        self.secret_file.set("")
        self.output_file.set("")
        self.show_result("")
        self.update_file_info()
        self.status_label.config(text="Ready")
        self.on_operation_change()