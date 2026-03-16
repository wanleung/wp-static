#!/usr/bin/env python3
"""
Helper script to find WordPress uploads directory

Copyright (C) 2026 Wan Leung Wong <me at wanleung dot com>
https://github.com/wanleung

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program. If not, see <https://www.gnu.org/licenses/>.
"""

import os
import sys
from pathlib import Path

def find_wordpress_uploads():
    """Try to locate WordPress uploads directory"""
    
    print("🔍 WordPress Uploads Finder")
    print("=" * 50)
    print()
    
    # Common WordPress installation paths
    common_paths = [
        # macOS (Local development)
        Path.home() / 'Sites' / 'wordpress' / 'wp-content' / 'uploads',
        Path('/Applications/MAMP/htdocs/wordpress/wp-content/uploads'),
        Path('/Applications/XAMPP/htdocs/wordpress/wp-content/uploads'),
        
        # Linux (Production/Development)
        Path('/var/www/html/wordpress/wp-content/uploads'),
        Path('/var/www/wordpress/wp-content/uploads'),
        Path('/usr/share/nginx/html/wordpress/wp-content/uploads'),
        Path('/home') / os.getenv('USER', 'user') / 'public_html/wp-content/uploads',
        
        # Current directory
        Path.cwd().parent / 'wordpress' / 'wp-content' / 'uploads',
        Path.cwd() / 'wordpress' / 'wp-content' / 'uploads',
    ]
    
    found = []
    
    print("Searching common WordPress locations...")
    print()
    
    for path in common_paths:
        if path.exists() and path.is_dir():
            # Count files
            try:
                file_count = sum(1 for _ in path.rglob('*') if _.is_file())
                if file_count > 0:
                    size_mb = sum(f.stat().st_size for f in path.rglob('*') if f.is_file()) / (1024 * 1024)
                    found.append({
                        'path': path,
                        'files': file_count,
                        'size_mb': size_mb
                    })
            except PermissionError:
                pass
    
    if found:
        print(f"✓ Found {len(found)} WordPress uploads director{'y' if len(found) == 1 else 'ies'}:")
        print()
        
        for i, info in enumerate(found, 1):
            print(f"{i}. {info['path']}")
            print(f"   → {info['files']} files ({info['size_mb']:.1f} MB)")
            print()
        
        print("📝 Add this to your config.json:")
        print()
        print(f'  "wordpress_uploads_path": "{found[0]["path"]}"')
        print()
        
    else:
        print("✗ No WordPress uploads directories found in common locations.")
        print()
        print("💡 Tips to find your uploads directory:")
        print()
        print("1. Check your WordPress installation directory:")
        print("   - Look for: your-wordpress/wp-content/uploads")
        print()
        print("2. Search your system:")
        print("   find / -type d -name 'uploads' -path '*/wp-content/*' 2>/dev/null")
        print()
        print("3. If WordPress is on a remote server:")
        print("   ssh user@server 'ls -la /var/www/html/wordpress/wp-content/uploads'")
        print()
        print("4. Check your WordPress wp-config.php for custom paths")
        print()
    
    # Also check for wp-config.php
    print("─" * 50)
    print()
    print("🔍 Looking for wp-config.php...")
    print()
    
    config_paths = [
        Path.home() / 'Sites' / 'wordpress' / 'wp-config.php',
        Path('/var/www/html/wordpress/wp-config.php'),
        Path('/Applications/MAMP/htdocs/wordpress/wp-config.php'),
        Path.cwd().parent / 'wordpress' / 'wp-config.php',
    ]
    
    for config_path in config_paths:
        if config_path.exists():
            print(f"✓ Found WordPress config: {config_path}")
            print()
            try:
                with open(config_path) as f:
                    for line in f:
                        if any(key in line for key in ['DB_NAME', 'DB_USER', 'DB_HOST']):
                            print(f"  {line.strip()}")
            except PermissionError:
                print("  (No permission to read file)")
            break
    else:
        print("✗ wp-config.php not found in common locations")
    
    print()

if __name__ == '__main__':
    find_wordpress_uploads()
