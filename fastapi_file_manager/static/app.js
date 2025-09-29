// FastAPI File Manager - JavaScript functionality

let currentTreeData = null;
let searchResults = [];

// Initialize the application
document.addEventListener('DOMContentLoaded', function() {
    loadFileTree();
    
    // Add event listeners
    document.getElementById('searchInput').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            searchFiles();
        }
    });
});

// Load file tree from API
async function loadFileTree() {
    try {
        const response = await fetch('/api/tree');
        const data = await response.json();
        currentTreeData = data.tree;
        renderFileTree(data.tree);
    } catch (error) {
        console.error('Error loading file tree:', error);
        document.getElementById('fileTree').innerHTML = '<p class="text-danger">Error loading file tree</p>';
    }
}

// Render file tree with exact format: 📁 folder_name                              📌 📁💻 ℹ️
function renderFileTree(treeData, container = null, parentContainer = null) {
    if (!container) {
        container = document.getElementById('fileTree');
        container.innerHTML = '';
    }
    
    if (!treeData) return;
    
    // Create file row element
    const fileRow = document.createElement('div');
    fileRow.className = 'file-row';
    fileRow.setAttribute('data-type', treeData.is_dir ? 'directory' : 'file');
    fileRow.setAttribute('data-path', treeData.path);
    fileRow.setAttribute('data-level', treeData.level || 0);
    fileRow.setAttribute('tabindex', '0'); // Make focusable for keyboard navigation
    
    // Create indentation - use CSS margin instead of spaces for better alignment
    const indentPx = (treeData.level || 0) * 20;
    
    // Create expand/collapse button for directories
    let expandButton = '';
    if (treeData.is_dir && treeData.children && treeData.children.length > 0) {
        const expanded = isExpanded(treeData.path);
        expandButton = `<button class="expand-btn" onclick="toggleExpand('${treeData.path}')" title="${expanded ? 'Collapse' : 'Expand'}">${expanded ? '▼' : '▶'}</button>`;
    } else if (treeData.is_dir) {
        expandButton = '<span class="expand-placeholder"></span>';
    } else {
        expandButton = '<span class="expand-placeholder"></span>';
    }
    
    // Create the row content with exact format
    fileRow.innerHTML = `
        <div class="file-name" style="margin-left: ${indentPx}px;">
            ${expandButton}
            <span class="file-icon">${treeData.icon}</span>
            <span class="file-text">${treeData.name}</span>
        </div>
        <div class="file-actions">
            <button class="action-btn" onclick="togglePin('${treeData.path}')" title="Pin/Unpin">
                ${treeData.is_pinned ? '📌' : '📌'}
            </button>
            <button class="action-btn" onclick="openExplorer('${treeData.path}')" title="Open in Explorer">📁</button>
            <button class="action-btn" onclick="openTerminal('${treeData.path}')" title="Open Terminal">💻</button>
            <button class="action-btn" onclick="showFileInfo('${treeData.path}')" title="Info">ℹ️</button>
        </div>
    `;
    
    container.appendChild(fileRow);
    
    // Render children if expanded and has children
    if (treeData.children && treeData.children.length > 0 && isExpanded(treeData.path)) {
        treeData.children.forEach(child => {
            renderFileTree(child, container, container);
        });
    }
}

// Track expanded state
let expandedPaths = new Set();

function isExpanded(path) {
    return expandedPaths.has(path);
}

function toggleExpand(path) {
    if (expandedPaths.has(path)) {
        expandedPaths.delete(path);
    } else {
        expandedPaths.add(path);
    }
    
    // Re-render the tree to reflect the change
    loadFileTree();
}

// Expand all directories
function expandAll() {
    if (!currentTreeData) return;
    
    function collectAllPaths(node) {
        if (node.is_dir && node.children && node.children.length > 0) {
            expandedPaths.add(node.path);
            node.children.forEach(child => collectAllPaths(child));
        }
    }
    
    collectAllPaths(currentTreeData);
    loadFileTree();
}

// Collapse all directories
function collapseAll() {
    expandedPaths.clear();
    loadFileTree();
}

// Expand/collapse with keyboard navigation
document.addEventListener('keydown', function(e) {
    if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;
    
    switch(e.key) {
        case 'ArrowRight':
            // Expand current focused item
            const focusedRow = document.querySelector('.file-row:focus');
            if (focusedRow) {
                const path = focusedRow.getAttribute('data-path');
                const expandBtn = focusedRow.querySelector('.expand-btn');
                if (expandBtn && !isExpanded(path)) {
                    toggleExpand(path);
                }
            }
            break;
        case 'ArrowLeft':
            // Collapse current focused item
            const focusedRowLeft = document.querySelector('.file-row:focus');
            if (focusedRowLeft) {
                const path = focusedRowLeft.getAttribute('data-path');
                const expandBtn = focusedRowLeft.querySelector('.expand-btn');
                if (expandBtn && isExpanded(path)) {
                    toggleExpand(path);
                }
            }
            break;
        case 'a':
            if (e.ctrlKey || e.metaKey) {
                e.preventDefault();
                expandAll();
            }
            break;
        case 'z':
            if (e.ctrlKey || e.metaKey) {
                e.preventDefault();
                collapseAll();
            }
            break;
    }
});

// Toggle pin status
async function togglePin(path) {
    try {
        const formData = new FormData();
        formData.append('path', path);
        
        const response = await fetch('/api/toggle-pin', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (result.success) {
            // Update the pin icon
            const pinButtons = document.querySelectorAll(`button[onclick="togglePin('${path}')"]`);
            pinButtons.forEach(btn => {
                btn.innerHTML = result.is_pinned ? '📌' : '📌';
                btn.style.color = result.is_pinned ? '#FFD700' : '#ffffff';
            });
            
            // Reload the page to update pinned items
            setTimeout(() => {
                location.reload();
            }, 500);
        }
    } catch (error) {
        console.error('Error toggling pin:', error);
        alert('Error toggling pin status');
    }
}

// Open in file explorer
async function openExplorer(path) {
    try {
        const formData = new FormData();
        formData.append('path', path);
        
        const response = await fetch('/api/open-explorer', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (!result.success) {
            alert('Failed to open in file explorer');
        }
    } catch (error) {
        console.error('Error opening explorer:', error);
        alert('Error opening file explorer');
    }
}

// Open terminal
async function openTerminal(path) {
    try {
        const formData = new FormData();
        formData.append('path', path);
        
        const response = await fetch('/api/open-terminal', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        
        if (!result.success) {
            alert('Failed to open terminal');
        }
    } catch (error) {
        console.error('Error opening terminal:', error);
        alert('Error opening terminal');
    }
}

// Show file info modal
async function showFileInfo(path) {
    try {
        const response = await fetch(`/api/file-info/${encodeURIComponent(path)}`);
        const fileInfo = await response.json();
        
        // Update modal content
        document.getElementById('fileInfoTitle').textContent = `File Info: ${fileInfo.name}`;
        
        let content = `
            <div class="row">
                <div class="col-md-6">
                    <p><strong>Path:</strong> ${fileInfo.path}</p>
                    <p><strong>Size:</strong> ${fileInfo.size} bytes</p>
                    <p><strong>Modified:</strong> ${new Date(fileInfo.modified).toLocaleString()}</p>
                    <p><strong>Type:</strong> ${fileInfo.is_dir ? 'Directory' : 'File'}</p>
                </div>
                <div class="col-md-6">
                    <p><strong>Icon:</strong> ${fileInfo.icon}</p>
                </div>
            </div>
        `;
        
        if (fileInfo.content && !fileInfo.is_dir) {
            content += `
                <hr>
                <h5>File Content:</h5>
                <pre style="background-color: #1a1a1a; padding: 15px; border-radius: 5px; max-height: 400px; overflow-y: auto;">${fileInfo.content}</pre>
            `;
        }
        
        document.getElementById('fileInfoBody').innerHTML = content;
        
        // Show modal
        const modal = new bootstrap.Modal(document.getElementById('fileInfoModal'));
        modal.show();
        
    } catch (error) {
        console.error('Error loading file info:', error);
        alert('Error loading file info');
    }
}

// Search files
async function searchFiles() {
    const query = document.getElementById('searchInput').value.trim();
    
    if (!query) {
        // Show file tree if no search query
        document.getElementById('searchResults').style.display = 'none';
        document.getElementById('fileTree').style.display = 'block';
        return;
    }
    
    try {
        const formData = new FormData();
        formData.append('query', query);
        
        const response = await fetch('/api/search', {
            method: 'POST',
            body: formData
        });
        
        const result = await response.json();
        searchResults = result.results;
        
        // Update search results display
        document.getElementById('searchTitle').textContent = `🔍 Search Results for: '${query}'`;
        
        const searchContainer = document.getElementById('searchResultsList');
        searchContainer.innerHTML = '';
        
        if (searchResults.length > 0) {
            searchResults.forEach(item => {
                const fileRow = document.createElement('div');
                fileRow.className = 'file-row';
                fileRow.setAttribute('data-type', item.is_dir ? 'directory' : 'file');
                fileRow.setAttribute('data-path', item.path);
                
                fileRow.innerHTML = `
                    <div class="file-name">
                        <span class="file-icon">${item.icon}</span>
                        <span class="file-text">${item.name}</span>
                    </div>
                    <div class="file-actions">
                        <button class="action-btn" onclick="togglePin('${item.path}')" title="Pin/Unpin">📌</button>
                        <button class="action-btn" onclick="openExplorer('${item.path}')" title="Open in Explorer">📁</button>
                        <button class="action-btn" onclick="openTerminal('${item.path}')" title="Open Terminal">💻</button>
                        <button class="action-btn" onclick="showFileInfo('${item.path}')" title="Info">ℹ️</button>
                    </div>
                `;
                
                searchContainer.appendChild(fileRow);
            });
        } else {
            searchContainer.innerHTML = '<p class="text-muted">No results found</p>';
        }
        
        // Show search results and hide file tree
        document.getElementById('searchResults').style.display = 'block';
        document.getElementById('fileTree').style.display = 'none';
        
    } catch (error) {
        console.error('Error searching files:', error);
        alert('Error searching files');
    }
}

// Change root path
async function changeRootPath() {
    const newPath = document.getElementById('rootPath').value.trim();
    
    if (!newPath) {
        alert('Please enter a valid path');
        return;
    }
    
    // For now, just reload the page with the new path
    // In a real implementation, you'd want to update the backend
    alert('Root path change functionality would need to be implemented in the backend');
}

// Navigate to a pinned path
function navigateToPath(path) {
    // This would navigate to the specific path in the file tree
    alert(`Navigate to: ${path}`);
}

// Unpin an item
async function unpinItem(path) {
    await togglePin(path);
}

// Utility function to format file sizes
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}
