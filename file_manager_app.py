import streamlit as st
import os
import json
import subprocess
import mimetypes
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import shutil

# Configuration
PINS_FILE = "pinned_items.json"
PROJECT_IGNORE_FILE = "project_ignore"
ROOT_PATH = os.path.expanduser("/media/ajay-dev/KRISHAN/MAV-LAB-Phase-4_tk/")  # Default to home directory, can be changed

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
            st.error("Failed to save pinned items")
    
    def load_project_ignore(self) -> List[str]:
        """Load project ignore patterns from file."""
        if self.project_ignore_file.exists():
            try:
                with open(self.project_ignore_file, 'r') as f:
                    lines = f.readlines()
                    # Filter out comments and empty lines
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
        
        # Check against ignore patterns
        for pattern in self.ignore_patterns:
            if pattern.endswith('/'):
                # Directory pattern
                if pattern.rstrip('/') in path_str.split('/'):
                    return True
            elif '*' in pattern:
                # Wildcard pattern
                import fnmatch
                if fnmatch.fnmatch(name, pattern):
                    return True
            else:
                # Exact match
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
            
            # Try to detect if it's a text file
            mime_type, _ = mimetypes.guess_type(str(path))
            if mime_type and mime_type.startswith('text/'):
                with open(path, 'r', encoding='utf-8') as f:
                    return f.read()
            else:
                # Try to read as text anyway
                try:
                    with open(path, 'r', encoding='utf-8') as f:
                        content = f.read()
                        # Check if content is mostly printable
                        if all(ord(c) < 128 or c.isspace() for c in content[:1000]):
                            return content
                except UnicodeDecodeError:
                    pass
                return "Binary file - cannot display as text"
        except (IOError, OSError) as e:
            return f"Error reading file: {e}"
    
    def create_item(self, parent_path: Path, name: str, is_dir: bool = False) -> bool:
        """Create new file or directory."""
        try:
            new_path = parent_path / name
            if is_dir:
                new_path.mkdir(exist_ok=True)
            else:
                new_path.touch()
            return True
        except (OSError, IOError):
            return False
    
    def delete_item(self, path: Path) -> bool:
        """Delete file or directory."""
        try:
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()
            return True
        except (OSError, IOError):
            return False
    
    def rename_item(self, path: Path, new_name: str) -> bool:
        """Rename file or directory."""
        try:
            new_path = path.parent / new_name
            path.rename(new_path)
            return True
        except (OSError, IOError):
            return False
    
    def open_in_explorer(self, path: Path):
        """Open path in system file explorer."""
        try:
            if path.is_dir():
                subprocess.run(['xdg-open', str(path)], check=True)
            else:
                subprocess.run(['xdg-open', str(path.parent)], check=True)
        except subprocess.CalledProcessError:
            st.error("Failed to open in file explorer")
    
    def open_terminal(self, path: Path):
        """Open terminal at specified path."""
        try:
            # Try different terminal emulators
            terminals = ['gnome-terminal', 'x-terminal-emulator', 'xterm', 'konsole']
            for terminal in terminals:
                try:
                    if terminal == 'gnome-terminal':
                        subprocess.run([terminal, '--working-directory', str(path)], check=True)
                    else:
                        subprocess.run([terminal, '-e', 'bash', '-c', f'cd "{path}" && bash'], check=True)
                    return
                except (subprocess.CalledProcessError, FileNotFoundError):
                    continue
            st.error("No terminal emulator found")
        except Exception as e:
            st.error(f"Failed to open terminal: {e}")
    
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

def render_file_tree_simple(path: Path, fm: FileManager, level: int = 0):
    """Render simple file tree with expanders."""
    if not path.exists() or fm.should_ignore(path):
        return
    
    # Get visible children (not ignored)
    try:
        all_children = [p for p in path.iterdir()]
        visible_children = [p for p in all_children if not fm.should_ignore(p)]
        children = sorted(visible_children, key=lambda x: (not x.is_dir(), x.name.lower()))
    except (OSError, IOError):
        return
    
    # If it's a directory with children, use expander
    if path.is_dir() and children:
        with st.expander(f"{fm.get_file_icon(path)} {path.name}", expanded=False):
            # Action icons as small buttons with custom CSS
            col_name, col_icons = st.columns([4, 1])
            with col_name:
                st.write("")  # Empty space for alignment
            with col_icons:
                # Small buttons with minimal styling
                icon_col1, icon_col2, icon_col3, icon_col4 = st.columns([1, 1, 1, 1])
                with icon_col1:
                    if st.button("📌 ", key=f"pin_{path}", help="Pin", type="secondary"):
                        fm.toggle_pin(path)
                        st.rerun()
                with icon_col2:
                    if st.button("📁 ", key=f"explorer_{path}", help="Open in Explorer", type="secondary"):
                        fm.open_in_explorer(path)
                with icon_col3:
                    if st.button("💻 ", key=f"terminal_{path}", help="Open Terminal", type="secondary"):
                        fm.open_terminal(path)
                with icon_col4:
                    if st.button("ℹ️ ", key=f"info_{path}", help="Info", type="secondary"):
                        st.session_state[f"show_info_{path}"] = True
            
            # Render children
            for child in children:
                render_file_tree_simple(child, fm, level + 1)
    
    # If it's a directory with no visible children, show as simple item
    elif path.is_dir():
        col_name, col_icons = st.columns([4, 1])
        with col_name:
            st.write(f"{fm.get_file_icon(path)} {path.name}")
        with col_icons:
            # Small buttons with minimal styling
            icon_col1, icon_col2, icon_col3, icon_col4 = st.columns([1, 1, 1, 1])
            with icon_col1:
                if st.button("📌", key=f"pin_{path}", help="Pin", type="secondary"):
                    fm.toggle_pin(path)
                    st.rerun()
            with icon_col2:
                if st.button("📁", key=f"explorer_{path}", help="Open in Explorer", type="secondary"):
                    fm.open_in_explorer(path)
            with icon_col3:
                if st.button("💻", key=f"terminal_{path}", help="Open Terminal", type="secondary"):
                    fm.open_terminal(path)
            with icon_col4:
                if st.button("ℹ️", key=f"info_{path}", help="Info", type="secondary"):
                    st.session_state[f"show_info_{path}"] = True
    
    # If it's a file, show as simple item
    else:
        col_name, col_icons = st.columns([4, 1])
        with col_name:
            st.write(f"{fm.get_file_icon(path)} {path.name}")
        with col_icons:
            # Small buttons with minimal styling
            icon_col1, icon_col2, icon_col3, icon_col4 = st.columns([1, 1, 1, 1])
            with icon_col1:
                if st.button("📌", key=f"pin_{path}", help="Pin", type="secondary"):
                    fm.toggle_pin(path)
                    st.rerun()
            with icon_col2:
                if st.button("📁", key=f"explorer_{path}", help="Open in Explorer", type="secondary"):
                    fm.open_in_explorer(path)
            with icon_col3:
                if st.button("💻", key=f"terminal_{path}", help="Open Terminal", type="secondary"):
                    fm.open_terminal(path)
            with icon_col4:
                if st.button("ℹ️", key=f"info_{path}", help="Info", type="secondary"):
                    st.session_state[f"show_info_{path}"] = True
    
    # Handle file info display
    if st.session_state.get(f"show_info_{path}", False):
        info = fm.get_file_info(path)
        with st.expander(f"File Info: {path.name}", expanded=True):
            st.write(f"**Path:** {path}")
            st.write(f"**Size:** {info['size']} bytes")
            st.write(f"**Modified:** {info['modified']}")
            st.write(f"**Type:** {'Directory' if info['is_dir'] else 'File'}")
            
            # If it's a text file, show content
            if not info['is_dir']:
                content = fm.read_text_file(path)
                if content and content != "Binary file - cannot display as text":
                    st.text_area("File Content:", value=content, height=200, key=f"content_{path}")
                else:
                    st.write(content)

def main():
    st.set_page_config(
        page_title="File Manager",
        page_icon="📁",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Custom CSS to make action buttons smaller and borderless
    st.markdown("""
    <style>
    /* Make action buttons smaller and more like icons */
    div[data-testid="column"] button[kind="secondary"] {
        padding: 0.25rem 0.5rem !important;
        font-size: 0.875rem !important;
        min-height: 1.5rem !important;
        border: none !important;
        background: transparent !important;
        box-shadow: none !important;
    }
    
    div[data-testid="column"] button[kind="secondary"]:hover {
        background: rgba(250, 250, 250, 0.1) !important;
        border: none !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Simple header
    st.title("📁 File Manager")
    
    # Initialize file manager
    if 'file_manager' not in st.session_state:
        st.session_state.file_manager = FileManager(ROOT_PATH)
    
    fm = st.session_state.file_manager
    
    # Sidebar
    with st.sidebar:
        st.header("🔍 Search & Navigation")
        
        # Root path configuration
        root_path = st.text_input("Root Path:", value=str(fm.root_path))
        if st.button("Change Root"):
            try:
                new_path = Path(root_path).resolve()
                if new_path.exists() and new_path.is_dir():
                    fm.root_path = new_path
                    st.success(f"Root path changed to {new_path}")
                    st.rerun()
                else:
                    st.error("Invalid path")
            except Exception as e:
                st.error(f"Error: {e}")
        
        # Search functionality
        search_query = st.text_input("🔍 Search files/folders:", placeholder="Enter search term...")
        
        # Pinned items section
        st.header("📌 Pinned Items")
        if fm.pinned_items:
            for pinned_path in fm.pinned_items:
                path = Path(pinned_path)
                if path.exists():
                    col1, col2 = st.columns([3, 1])
                    with col1:
                        if st.button(f"{fm.get_file_icon(path)} {path.name}", key=f"pinned_{path}"):
                            st.session_state.selected_path = str(path)
                    with col2:
                        if st.button("❌", key=f"unpin_{path}"):
                            fm.toggle_pin(path)
                            st.rerun()
                else:
                    # Remove non-existent pinned items
                    fm.pinned_items.remove(pinned_path)
                    fm.save_pins()
                    st.rerun()
        else:
            st.write("No pinned items")
    
    # Main content area - simple two column layout
    col_main, col_stats = st.columns([3, 1])
    
    with col_main:
        # Current directory header
        st.subheader(f"📂 {fm.root_path.name}")
        st.caption(f"Path: {fm.root_path}")
        
        # Search results or full tree
        if search_query:
            st.subheader(f"🔍 Search Results for: '{search_query}'")
            results = fm.search_files(search_query, fm.root_path)
            
            if results:
                for result in results:
                    col1, col2, col3 = st.columns([3, 1, 1])
                    with col1:
                        st.write(f"{fm.get_file_icon(result)} {result.name}")
                    with col2:
                        if st.button("📌", key=f"search_pin_{result}", help="Pin"):
                            fm.toggle_pin(result)
                            st.rerun()
                    with col3:
                        if st.button("📁", key=f"search_open_{result}", help="Open"):
                            fm.open_in_explorer(result)
            else:
                st.write("No results found")
        else:
            # Simple directory tree
            render_file_tree_simple(fm.root_path, fm)
    
    with col_stats:
        # Simple stats
        st.subheader("📊 Stats")
        st.metric("📌 Pinned", len(fm.pinned_items))
        
        # Recent pinned items
        if fm.pinned_items:
            st.subheader("🔥 Recent Pins")
            for pinned in fm.pinned_items[-3:]:  # Show last 3
                path = Path(pinned)
                if path.exists():
                    st.caption(f"{fm.get_file_icon(path)} {path.name}")

if __name__ == "__main__":
    main()