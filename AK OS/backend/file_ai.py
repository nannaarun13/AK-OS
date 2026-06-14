import os
import subprocess

# ==========================================
# SEARCH FILES
# ==========================================

def search_file(filename, search_path="C:\\"):

    matches = []

    for root, dirs, files in os.walk(search_path):

        for file in files:

            if filename.lower() in file.lower():

                full_path = os.path.join(
                    root,
                    file
                )

                matches.append(full_path)

                if len(matches) >= 10:

                    return matches

    return matches

# ==========================================
# OPEN FILE
# ==========================================

def open_file(filepath):

    try:

        os.startfile(filepath)

        return f"Opening {filepath}"

    except Exception as e:

        return str(e)

# ==========================================
# OPEN FOLDER
# ==========================================

def open_folder(folder):

    folders = {

        "downloads": os.path.expanduser(
            "~/Downloads"
        ),

        "documents": os.path.expanduser(
            "~/Documents"
        ),

        "desktop": os.path.expanduser(
            "~/Desktop"
        ),

        "pictures": os.path.expanduser(
            "~/Pictures"
        )

    }

    if folder.lower() in folders:

        path = folders[folder.lower()]

        os.startfile(path)

        return f"Opening {folder}"

    return "Folder not found"

# ==========================================
# AI FILE SEARCH
# ==========================================

def ai_find_and_open(filename):

    files = search_file(filename)

    if not files:

        return "File not found"

    file_path = files[0]

    os.startfile(file_path)

    return f"Opening {file_path}"

# ==========================================
# LIST FILES
# ==========================================

def list_folder(path):

    try:

        files = os.listdir(path)

        return "\n".join(files[:50])

    except Exception as e:

        return str(e)