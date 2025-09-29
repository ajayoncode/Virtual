# FastAPI File Manager

A modern file manager web application built with FastAPI and Jinja2 templates, featuring the exact UI format: `📁 folder_name                              📌 📁💻 ℹ️`

## Features

- **Exact UI Format**: Displays files and folders in the requested format with proper spacing
- **File Operations**: Pin/unpin, open in explorer, open terminal, show file info
- **Search**: Real-time file and folder search functionality
- **Pinned Items**: Sidebar with pinned items for quick access
- **File Info Modal**: Detailed file information with content preview
- **Responsive Design**: Works on desktop and mobile devices
- **Dark Theme**: Modern dark theme matching the original design

## Installation

1. Navigate to the fastapi_file_manager directory:
   ```bash
   cd fastapi_file_manager
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Run the application:
   ```bash
   ./run.sh
   ```

   Or manually:
   ```bash
   uvicorn main:app --host 0.0.0.0 --port 8000 --reload
   ```

4. Open your browser to: http://localhost:8000

## API Endpoints

- `GET /` - Main file manager interface
- `GET /api/tree` - Get file tree data
- `POST /api/toggle-pin` - Toggle pin status for a path
- `POST /api/open-explorer` - Open path in file explorer
- `POST /api/open-terminal` - Open terminal at path
- `GET /api/file-info/{path}` - Get file information
- `POST /api/search` - Search for files/folders

## Configuration

The application uses the following configuration files:
- `pinned_items.json` - Stores pinned items
- `project_ignore` - File ignore patterns

## File Structure

```
fastapi_file_manager/
├── main.py                 # Main FastAPI application
├── requirements.txt        # Python dependencies
├── run.sh                 # Startup script
├── README.md              # This file
├── templates/
│   └── index.html         # Main HTML template
└── static/
    ├── style.css          # CSS styling
    └── app.js             # JavaScript functionality
```

## UI Format

The application displays files and folders in the exact format requested:
```
📁 folder_name                              📌 📁💻 ℹ️
```

Where:
- 📁 = File/folder icon
- folder_name = Name of the file/folder
- 📌 = Pin/Unpin button
- 📁 = Open in Explorer button
- 💻 = Open Terminal button
- ℹ️ = Show Info button

## Dependencies

- FastAPI 0.104.1
- Uvicorn 0.24.0
- Jinja2 3.1.2
- Python-multipart 0.0.6

## Development

The application runs with auto-reload enabled for development. Any changes to the Python files will automatically restart the server.

For production deployment, remove the `--reload` flag and configure proper WSGI server settings.
