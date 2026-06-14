def launch():
    try:
        import customtkinter as ctk
    except Exception as exc:
        return f"Command palette unavailable: {exc}"

    app = ctk.CTk()
    app.geometry("700x160")
    app.title("AK AI Command Palette")
    app.attributes("-topmost", True)

    entry = ctk.CTkEntry(app, width=620, height=45, placeholder_text="Type AI command...")
    entry.pack(pady=20)
    status = ctk.CTkLabel(app, text="Ready")
    status.pack(pady=8)

    def execute_command(_event=None):
        command = entry.get().strip()
        if command.lower() == "exit":
            app.destroy()
            return
        status.configure(text=f"Command received: {command}")

    entry.bind("<Return>", execute_command)
    app.mainloop()
    return "Command palette closed"


if __name__ == "__main__":
    print(launch())
