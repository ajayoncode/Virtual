# File Manager App

A complete, minimal, and extendable MVP Streamlit file manager for managing local masterdata.

## Features

✅ **Interactive File Tree**
- Collapsible/expandable folders with icons
- File type icons (💻 code, 📄 text, 🖼️ images, etc.)
- Click to expand/collapse directories

✅ **File Operations**
- Create new files and folders
- Delete files and folders with confirmation
- Rename files and folders inline

✅ **System Integration**
- Open containing folder in Ubuntu file explorer (`xdg-open`)
- Open terminal at selected path (supports multiple terminal emulators)

✅ **Search & Navigation**
- Advanced search by file/folder name (case-insensitive)
- Search results with highlighting and quick actions
- Navigate to any path as root directory

✅ **Pinned Items**
- Pin/unpin files and folders for quick access
- Persistent storage across app restarts (JSON file)
- Dedicated sidebar section for pinned items

✅ **File Content Display**
- View text file contents directly in the app
- Binary file detection and metadata display
- File information (size, modified date, type)

## Installation & Usage

1. **Create and activate virtual environment:**
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```

2. **Install Streamlit:**
   ```bash
   pip install streamlit
   ```

3. **Run the app:**
   
   **Option A - Manual:**
   ```bash
   streamlit run file_manager_app.py
   ```
   
   **Option B - Using startup script:**
   ```bash
   chmod +x run_app.sh
   ./run_app.sh
   ```

4. **Access in browser:**
   - Default: http://localhost:8501
   - The app will automatically open in your default browser

## Usage Tips

- **📂/📁** Click to expand/collapse folders
- **📌** Pin important files/folders for quick access
- **⚙️** Access actions menu (rename, delete, open in explorer, terminal)
- **ℹ️** View file information and content
- **🔍** Use search to quickly find files/folders
- **📁/📄** Create new folders/files using sidebar buttons

## Configuration

- **Default Root Path:** Your home directory (`~`)
- **Change Root:** Use the sidebar to navigate to any directory
- **Pins Storage:** `pinned_items.json` (created automatically)

## Technical Details

- **Framework:** Streamlit + Python standard libraries
- **File Operations:** Uses `pathlib.Path` and `shutil`
- **System Integration:** `subprocess` for external applications
- **Persistence:** JSON for pinned items storage
- **Icons:** Unicode emojis for cross-platform compatibility

## Extensibility

The code is modular and easily extensible:

- `FileManager` class handles all file operations
- Separate functions for tree rendering, search, and UI components
- Clean separation of concerns for easy feature additions
- Session state management for UI interactions

## Requirements

- Python 3.7+
- Streamlit >= 1.28.0
- Linux/Ubuntu (for `xdg-open` and terminal integration)

---

**Ready to manage your files! 🚀**
