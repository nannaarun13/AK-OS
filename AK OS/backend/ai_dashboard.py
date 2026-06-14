def launch():
    try:
        import customtkinter as ctk
    except Exception as exc:
        return f"Dashboard UI unavailable: {exc}"

    app = ctk.CTk()
    app.geometry("1000x650")
    app.title("AK OS Dashboard")

    title = ctk.CTkLabel(app, text="AK OS DASHBOARD", font=("Arial", 28, "bold"))
    title.pack(pady=24)

    status = ctk.CTkLabel(app, text="AK OS backend services are managed by run.py")
    status.pack(pady=12)

    app.mainloop()
    return "Dashboard closed"


if __name__ == "__main__":
    print(launch())
