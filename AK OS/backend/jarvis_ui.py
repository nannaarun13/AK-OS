def launch():
    try:
        import customtkinter as ctk
    except Exception as exc:
        return f"Jarvis UI unavailable: {exc}"

    app = ctk.CTk()
    app.geometry("800x520")
    app.title("AK OS Assistant")
    ctk.CTkLabel(app, text="AK OS ASSISTANT", font=("Arial", 26, "bold")).pack(pady=24)
    ctk.CTkLabel(app, text="Backend brain: run.py").pack(pady=8)
    app.mainloop()
    return "Jarvis UI closed"


if __name__ == "__main__":
    print(launch())
