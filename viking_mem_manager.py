"""
viking_mem_manager.py

This module manages the underlying storage and context memory structures
supporting the Takens-Koopman framework. It ensures observational data streams
are efficiently organized and retrievable for delay-embedding and Koopman analysis.
"""

import os
import shutil
import glob

# Configuration
WORKSPACE_ROOT = "/Users/clawdbot/.openclaw/workspace"
SHARED_MEMORY_PATH = os.path.join(WORKSPACE_ROOT, "memory", "shared")

def create_abstract(directory):
    """
    Scans .md files in the given directory and generates a summary file named .abstract.
    For this implementation, the summary consists of the first few lines of each file.
    """
    abstract_content = []
    md_files = glob.glob(os.path.join(directory, "*.md"))
    
    for file_path in md_files:
        filename = os.path.basename(file_path)
        with open(file_path, 'r') as f:
            lines = f.readlines()
            # Extract header or first 3 lines as summary
            summary = "".join(lines[:3]).strip()
            abstract_content.append(f"File: {filename}\nSummary: {summary}\n---\n")
    
    abstract_path = os.path.join(directory, ".abstract")
    with open(abstract_path, 'w') as f:
        f.write("\n".join(abstract_content))
    print(f"Generated .abstract in {directory}")

def load_l1_memory(directory):
    """
    Loads L1 memory: .abstract files and full content of files with P0 tags.
    """
    memory_content = []
    
    # Load .abstract
    abstract_path = os.path.join(directory, ".abstract")
    if os.path.exists(abstract_path):
        with open(abstract_path, 'r') as f:
            memory_content.append(f"=== L1 Abstract ({directory}) ===\n" + f.read())
    
    # Load P0 tagged files
    # Assuming P0 tag is in the filename or header. Here checking filename for '_P0'.
    p0_files = glob.glob(os.path.join(directory, "*_P0*.md"))
    for file_path in p0_files:
        with open(file_path, 'r') as f:
             memory_content.append(f"=== L1 High Priority ({os.path.basename(file_path)}) ===\n" + f.read())
             
    return "\n".join(memory_content)

def load_l2_memory(file_path):
    """
    Loads L2 memory: Full content of a specific file on demand.
    """
    if os.path.exists(file_path):
        with open(file_path, 'r') as f:
            return f.read()
    return None

def tag_file(file_path, priority):
    """
    Tags a file with a priority level (P0, P1, P2).
    Renames file to include priority tag (e.g., note.md -> note_P0.md).
    """
    directory, filename = os.path.split(file_path)
    base, ext = os.path.splitext(filename)
    
    # Remove existing tags if any
    for tag in ['_P0', '_P1', '_P2']:
        base = base.replace(tag, '')
        
    new_filename = f"{base}_{priority}{ext}"
    new_path = os.path.join(directory, new_filename)
    
    os.rename(file_path, new_path)
    print(f"Tagged {filename} as {priority} -> {new_filename}")
    return new_path

def prune_memory(directory):
    """
    Prunes files based on priority.
    - P0: Kept indefinitely.
    - P1: Kept for standard duration (mock logic).
    - P2: Candidates for deletion or archiving.
    """
    # Mock pruning logic: delete P2 files
    p2_files = glob.glob(os.path.join(directory, "*_P2*.md"))
    for file_path in p2_files:
        os.remove(file_path)
        print(f"Pruned (Deleted) low priority file: {file_path}")

def sync_shared_memory(local_directory):
    """
    Syncs files between the local directory and the shared memory location.
    Simple implementation: Copy new/modified files to shared.
    """
    if not os.path.exists(SHARED_MEMORY_PATH):
        os.makedirs(SHARED_MEMORY_PATH)
        
    # Copy from local to shared
    for file_path in glob.glob(os.path.join(local_directory, "*.md")):
        shutil.copy2(file_path, SHARED_MEMORY_PATH)
        print(f"Synced {file_path} to {SHARED_MEMORY_PATH}")

    # Copy from shared to local (optional, basic sync)
    for file_path in glob.glob(os.path.join(SHARED_MEMORY_PATH, "*.md")):
        local_target = os.path.join(local_directory, os.path.basename(file_path))
        if not os.path.exists(local_target):
             shutil.copy2(file_path, local_directory)
             print(f"Synced {file_path} from shared to {local_directory}")

if __name__ == "__main__":
    # Example usage / Test
    test_dir = os.path.join(WORKSPACE_ROOT, "test_memory")
    if not os.path.exists(test_dir):
        os.makedirs(test_dir)
    
    # Create dummy files
    with open(os.path.join(test_dir, "note1.md"), 'w') as f:
        f.write("# Meeting Notes\nImportant details here.\nAction items.")
    with open(os.path.join(test_dir, "note2.md"), 'w') as f:
        f.write("# Random Thoughts\nNot very important.\nMaybe delete later.")
        
    # Test Abstraction
    create_abstract(test_dir)
    
    # Test Tagging
    p0_file = tag_file(os.path.join(test_dir, "note1.md"), "P0")
    p2_file = tag_file(os.path.join(test_dir, "note2.md"), "P2")
    
    # Test L1 Loading
    print("\n--- L1 Memory Content ---")
    print(load_l1_memory(test_dir))
    
    # Test Pruning
    prune_memory(test_dir)
    
    # Test Sync
    sync_shared_memory(test_dir)
