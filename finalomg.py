import tkinter as tk  
from tkinter import filedialog, messagebox  
import subprocess  
import os  
  
# -------------------------------  
# Import Video  
# -------------------------------  
def import_video():  
    global file_path  
    file_path = filedialog.askopenfilename(  
        title="Select a Video",  
        filetypes=[("Video Files", ".mp4;.avi;.mov;.mkv")]  
    )  
    if file_path:  
        messagebox.showinfo("Success", "Video Imported Successfully!")  
        trim_btn.place(relx=0.5, rely=0.6, anchor="center")  # Show Trim button after import  
  
# -------------------------------  
# Run trim.py file  
# -------------------------------  
def call_trim():  
    global trimmed_path  
    try:  
        subprocess.run(["python", "trim.py",file_path], check=True)  
  
        trimmed_path = "final_trimmed.mp4"  
  
        if os.path.exists(trimmed_path):  
            messagebox.showinfo("Success", "Video Trimmed Successfully!")  
            preview_btn.place(relx=0.5, rely=0.7, anchor="center")  
        else:  
            messagebox.showwarning("Warning", "Trim script ran, but no trimmed video found!")  
    except Exception as e:  
        messagebox.showerror("Error", f"Failed to run trim.py\n{e}")  
  
  
# -------------------------------  
# Preview Trimmed Video  
# -------------------------------  
def preview_video():  
    try:  
        if os.path.exists(trimmed_path):  
            os.startfile(trimmed_path)  # Windows  
            # subprocess.run(["open", trimmed_path])   # Mac  
            # subprocess.run(["xdg-open", trimmed_path])  # Linux  
  
            # Show satisfaction options after preview  
            satisfied_label.place(relx=0.5, rely=0.78, anchor="center")  
            satisfied_yes.place(relx=0.4, rely=0.82, anchor="center")  
            satisfied_no.place(relx=0.6, rely=0.82, anchor="center")  
        else:  
            messagebox.showerror("Error", "Trimmed video not found!")  
    except Exception as e:  
        messagebox.showerror("Error", f"Preview failed\n{e}")  
  
  
# -------------------------------  
# Handle satisfaction choice  
# -------------------------------  
def check_satisfaction():  
    if satisfied_var.get() == 1:  # satisfied  
        prompt_entry.place_forget()  
        send_btn.place_forget()  
        save_btn.place(relx=0.5, rely=0.9, anchor="center")  
    elif satisfied_var.get() == 2:  # not satisfied  
        prompt_entry.place(relx=0.5, rely=0.87, anchor="center")  
        send_btn.place(relx=0.8, rely=0.87, anchor="center")  
        save_btn.place(relx=0.5, rely=0.95, anchor="center")  
  
  
# -------------------------------  
# Run prompt.py with user input  
# -------------------------------  
def send_prompt():  
    user_prompt = prompt_entry.get()  
    if not user_prompt.strip():  
        messagebox.showwarning("Warning", "Please enter a prompt!")  
        return  
    try:  
        subprocess.run(["python", "prompt.py", user_prompt], check=True)  
        messagebox.showinfo("Success", "Prompt file executed with your input!")  
    except Exception as e:  
        messagebox.showerror("Error", f"Failed to run prompt.py\n{e}")  
  
  
# -------------------------------  
# Save video (always mp4)  
# -------------------------------  
def save_video():  
    try:  
        messagebox.showinfo("Saved", "Video saved successfully in .mp4 format")  
    except Exception as e:  
        messagebox.showerror("Error", f"Save failed\n{e}")  
  
  
# -------------------------------  
# Root Window  
# -------------------------------  
root = tk.Tk()  
root.title("AI Automated Video Editor")  
root.geometry("600x400")  
root.configure(bg="black")  
  
# Import Button  
import_btn = tk.Button(  
    root, text="Import Video",  
    font=("Arial", 16, "bold"),  
    bg="orange", fg="white",  
    padx=30, pady=15,  
    command=import_video  
)  
import_btn.place(relx=0.5, rely=0.5, anchor="center")  
  
# Trim Button (hidden first)  
trim_btn = tk.Button(  
    root, text="Trim Video",  
    font=("Arial", 14, "bold"),  
    bg="orange", fg="white",  
    command=call_trim  
)  
  
# Preview Button (hidden first)  
preview_btn = tk.Button(  
    root, text="Preview Trimmed Video",  
    font=("Arial", 14, "bold"),  
    bg="orange", fg="white",  
    command=preview_video  
)  
  
# Satisfaction options (hidden first)  
satisfied_var = tk.IntVar()  
satisfied_label = tk.Label(root, text="Are you satisfied?", font=("Arial", 12), bg="black", fg="white")  
satisfied_yes = tk.Radiobutton(root, text="Yes", variable=satisfied_var, value=1,  
                               command=check_satisfaction, bg="black", fg="white", selectcolor="black")  
satisfied_no = tk.Radiobutton(root, text="No", variable=satisfied_var, value=2,  
                              command=check_satisfaction, bg="black", fg="white", selectcolor="black")  
  
# Prompt Entry (hidden first)  
prompt_entry = tk.Entry(root, font=("Arial", 12), width=30)  
  
# Send Button (for prompt)  
send_btn = tk.Button(  
    root, text="Send",  
    font=("Arial", 12, "bold"),  
    bg="orange", fg="white",  
    command=send_prompt  
)  
  
# Save Button (hidden first)  
save_btn = tk.Button(  
    root, text="Save Video (.mp4)",  
    font=("Arial", 14, "bold"),  
    bg="orange", fg="white",  
    command=save_video  
)  
  
root.mainloop()