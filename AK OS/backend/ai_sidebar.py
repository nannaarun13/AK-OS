def launch():
    try:
        import customtkinter as ctk
    except Exception as exc:
        return f"Sidebar UI unavailable: {exc}"

    app = ctk.CTk()
    app.geometry("360x700")
    app.title("AK OS Sidebar")
    ctk.CTkLabel(app, text="AK OS SIDEBAR", font=("Arial", 22, "bold")).pack(pady=20)
    ctk.CTkLabel(app, text="Use run.py for backend services.").pack(pady=8)
    app.mainloop()
    return "Sidebar closed"


if __name__ == "__main__":
    print(launch())
