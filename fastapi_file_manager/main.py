from fastapi import FastAPI, Request, Form, HTTPException, Depends
from fastapi.responses import HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pathlib import Path
import json
import os
import subprocess
import mimetypes
import shutil
from datetime import datetime
from typing import Dict, List, Optional
import fnmatch

# Configuration
PINS_FILE = "../pinned_items.json"
PROJECT_IGNORE_FILE = "../project_ignore"
ROOT_PATH = os.path.expanduser("/media/ajay-dev/KRISHAN/MAV-LAB-Phase-4_tk/")

app = FastAPI(title="File Manager", description="FastAPI File Manager with exact UI format")

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

# Setup templates
templates = Jinja2Templates(directory="templates")

class FileManager:
    def __init__(self, root_path: str):
        self.root_path = Path(root_path).resolve()
        self.pins_file = Path(PINS_FILE)
        self.project_ignore_file = Path(PROJECT_IGNORE_FILE)
        self.pinned_items = self.load_pins()
        self.ignore_patterns = self.load_project_ignore()
        
    def load_pins(self) -> List[str]:
        """Load pinned items from JSON file."""
        if self.pins_file.exists():
            try:
                with open(self.pins_file, 'r') as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return []
        return []
    
    def save_pins(self):
        """Save pinned items to JSON file."""
        try:
            with open(self.pins_file, 'w') as f:
                json.dump(self.pinned_items, f, indent=2)
        except IOError:
            raise HTTPException(status_code=500, detail="Failed to save pinned items")
    
    def load_project_ignore(self) -> List[str]:
        """Load project ignore patterns from file."""
        if self.project_ignore_file.exists():
            try:
                with open(self.project_ignore_file, 'r') as f:
                    lines = f.readlines()
                    patterns = []
                    for line in lines:
                        line = line.strip()
                        if line and not line.startswith('#'):
                            patterns.append(line)
                    return patterns
            except IOError:
                return []
        return []
    
    def should_ignore(self, path: Path) -> bool:
        """Check if file/folder should be ignored based on project ignore patterns."""
        path_str = str(path)
        name = path.name
        
        for pattern in self.ignore_patterns:
            if pattern.endswith('/'):
                if pattern.rstrip('/') in path_str.split('/'):
                    return True
            elif '*' in pattern:
                if fnmatch.fnmatch(name, pattern):
                    return True
            else:
                if pattern == name or pattern in path_str:
                    return True
        return False
    
    def is_pinned(self, path: str) -> bool:
        """Check if a path is pinned."""
        return str(path) in self.pinned_items
    
    def toggle_pin(self, path: str):
        """Toggle pin status for a path."""
        path_str = str(path)
        if path_str in self.pinned_items:
            self.pinned_items.remove(path_str)
        else:
            self.pinned_items.append(path_str)
        self.save_pins()
    
    def get_file_icon(self, path: Path) -> str:
        """Get appropriate icon for file/folder."""
        if path.is_dir():
            return "📁"
        elif path.suffix.lower() in ['.py', '.js', '.ts', '.java', '.cpp', '.c', '.h']:
            return "📄"
        elif path.suffix.lower() in ['.txt', '.md', '.rst']:
            return "📄"
        elif path.suffix.lower() in ['.jpg', '.jpeg', '.png', '.gif', '.svg']:
            return "🖼️"
        elif path.suffix.lower() in ['.pdf']:
            return "📕"
        elif path.suffix.lower() in ['.zip', '.tar', '.gz', '.rar']:
            return "📦"
        elif path.suffix.lower() in ['.mp3', '.wav', '.flac']:
            return "🎵"
        elif path.suffix.lower() in ['.mp4', '.avi', '.mkv']:
            return "🎬"
        else:
            return "📄"
    
    def get_file_info(self, path: Path) -> Dict:
        """Get file metadata."""
        try:
            stat = path.stat()
            return {
                'size': stat.st_size,
                'modified': datetime.fromtimestamp(stat.st_mtime),
                'is_dir': path.is_dir(),
                'exists': path.exists()
            }
        except (OSError, IOError):
            return {'size': 0, 'modified': None, 'is_dir': False, 'exists': False}
    
    def read_text_file(self, path: Path, max_size: int = 1024*1024) -> Optional[str]:
        """Read text file content with size limit."""
        try:
            if path.stat().st_size > max_size:
                return f"File too large ({path.stat().st_size} bytes). Max size: {max_size} bytes"
            
            mime_type, _ = mimetypes.guess_type(str(path))
            if mime_type and mime_type.startswith('text/'):
                with open(path, 'r', encoding='utf-8') as f:
                    return f.read()
            else:
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        if all(ord(c) < 128 or c.isspace() for c in content[:1000]):
                            return content
                except UnicodeDecodeError:
                    pass
                return "Binary file - cannot display as text"
        except (IOError, OSError) as e:
            return f"Error reading file: {e}"
    
    def search_files(self, query: str, path: Path = None) -> List[Path]:
        """Search for files/folders by name, excluding ignored files."""
        if path is None:
            path = self.root_path
        
        results = []
        query_lower = query.lower()
        
        try:
            for item in path.rglob('*'):
                if not self.should_ignore(item) and query_lower in item.name.lower():
                    results.append(item)
        except (OSError, IOError):
            pass
        
        return sorted(results)
    
    def open_in_explorer(self, path: Path):
        """Open path in system file explorer."""
        try:
            if path.is_dir():
                subprocess.run(['xdg-open', str(path)], check=True)
            else:
                subprocess.run(['xdg-open', str(path.parent)], check=True)
            return True
        except subprocess.CalledProcessError:
            return False
    
    def open_terminal(self, path: Path):
        """Open terminal at specified path."""
        try:
            terminals = ['gnome-terminal', 'x-terminal-emulator', 'xterm', 'konsole']
            for terminal in terminals:
                try:
                    if terminal == 'gnome-terminal':
                        subprocess.run([terminal, '--working-directory', str(path)], check=True)
                    else:
                        subprocess.run([terminal, '-e', 'bash', '-c', f'cd "{path}" && bash'], check=True)
                    return True
                except (subprocess.CalledProcessError, FileNotFoundError):
                    continue
            return False
        except Exception:
            return False

# Global file manager instance
fm = FileManager(ROOT_PATH)

def get_file_manager():
    return fm

@app.get("/", response_class=HTMLResponse)
async def index(request: Request, file_manager: FileManager = Depends(get_file_manager)):
    """Main file manager page."""
    return templates.TemplateResponse("index.html", {
        "request": request,
        "root_path": file_manager.root_path,
        "pinned_items": file_manager.pinned_items
    })

@app.get("/api/tree")
async def get_file_tree(request: Request, file_manager: FileManager = Depends(get_file_manager)):
    """API endpoint to get file tree data."""
    try:
        tree_data = build_tree_data(file_manager.root_path, file_manager)
        return {"tree": tree_data}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/toggle-pin")
async def toggle_pin(path: str = Form(...), file_manager: FileManager = Depends(get_file_manager)):
    """Toggle pin status for a path."""
    try:
        file_manager.toggle_pin(path)
        return {"success": True, "is_pinned": file_manager.is_pinned(path)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/open-explorer")
async def open_explorer(path: str = Form(...), file_manager: FileManager = Depends(get_file_manager)):
    """Open path in file explorer."""
    try:
        path_obj = Path(path)
        success = file_manager.open_in_explorer(path_obj)
        return {"success": success}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/open-terminal")
async def open_terminal(path: str = Form(...), file_manager: FileManager = Depends(get_file_manager)):
    """Open terminal at path."""
    try:
        path_obj = Path(path)
        success = file_manager.open_terminal(path_obj)
        return {"success": success}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/file-info/{path:path}")
async def get_file_info(path: str, file_manager: FileManager = Depends(get_file_manager)):
    """Get file information."""
    try:
        path_obj = Path(path)
        if not path_obj.exists():
            raise HTTPException(status_code=404, detail="File not found")
        
        info = file_manager.get_file_info(path_obj)
        info['path'] = str(path_obj)
        info['name'] = path_obj.name
        info['icon'] = file_manager.get_file_icon(path_obj)
        
        # Add file content for text files
        if not info['is_dir']:
            content = file_manager.read_text_file(path_obj)
            info['content'] = content
        
        return info
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/search")
async def search_files(query: str = Form(...), file_manager: FileManager = Depends(get_file_manager)):
    """Search for files/folders."""
    try:
        results = file_manager.search_files(query, file_manager.root_path)
        search_results = []
        for result in results:
            search_results.append({
                'path': str(result),
                'name': result.name,
                'icon': file_manager.get_file_icon(result),
                'is_dir': result.is_dir()
            })
        return {"results": search_results}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

def build_tree_data(path: Path, file_manager: FileManager, level: int = 0) -> Dict:
    """Build tree data structure for the frontend."""
    if not path.exists() or file_manager.should_ignore(path):
        return {}
    
    data = {
        'path': str(path),
        'name': path.name,
        'icon': file_manager.get_file_icon(path),
        'is_dir': path.is_dir(),
        'is_pinned': file_manager.is_pinned(str(path)),
        'level': level,
        'children': []
    }
    
    if path.is_dir():
        try:
            all_children = [p for p in path.iterdir()]
            visible_children = [p for p in all_children if not file_manager.should_ignore(p)]
            children = sorted(visible_children, key=lambda x: (not x.is_dir(), x.name.lower()))
            
            for child in children:
                child_data = build_tree_data(child, file_manager, level + 1)
                if child_data:
                    data['children'].append(child_data)
        except (OSError, IOError):
            pass
    
    return data

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
