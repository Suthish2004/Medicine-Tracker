#!/usr/bin/env python3
"""
Script to fix all .html redirects to Flask routes
"""
import os
import re

# Mapping of .html files to Flask routes
REDIRECT_MAP = {
    'category.html': '/category',
    'login.html': '/login',
    '1st.html': '/',
    'shop.html': '/shop',
    'medicine.html': '/medicine',
    'kit.html': '/my-kit',
    'order.html': '/order',
    'order-success.html': '/order-success',
    'siddha.html': '/siddha',
    'diet.html': '/diet',
    'prescription.html': '/prescription',
    'prescription-scanner.html': '/prescription-scanner',
    'prescription-clean.html': '/prescription-clean',
    'default.html': '/my-kit',  # default.html is the kit page
}

def fix_file(filepath):
    """Fix .html redirects in a single file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        changes_made = 0
        
        # Fix window.location.href redirects
        for html_file, route in REDIRECT_MAP.items():
            # Pattern 1: window.location.href = "file.html"
            pattern1 = rf'window\.location\.href\s*=\s*["\']({re.escape(html_file)})'
            replacement1 = f'window.location.href = "{route}'
            content, count1 = re.subn(pattern1, replacement1, content)
            changes_made += count1
            
            # Pattern 2: window.location.href = 'file.html'
            pattern2 = rf"window\.location\.href\s*=\s*['\"]({re.escape(html_file)})"
            replacement2 = f'window.location.href = "{route}'
            content, count2 = re.subn(pattern2, replacement2, content)
            changes_made += count2
        
        # Fix href="file.html" in links (but not external links or already fixed ones)
        for html_file, route in REDIRECT_MAP.items():
            # Only fix if not already a route (doesn't start with /)
            pattern = rf'href=["\'](?!http|/|{{)({re.escape(html_file)})'
            replacement = f'href="{route}'
            content, count = re.subn(pattern, replacement, content)
            changes_made += count
        
        # Save if changes were made
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            print(f"[+] Fixed {changes_made} redirects in {filepath}")
            return True
        else:
            print(f"[-] No changes needed in {filepath}")
            return False
            
    except Exception as e:
        print(f"[!] Error processing {filepath}: {e}")
        return False

def main():
    """Main function to process all HTML files"""
    templates_dir = 'templates'
    total_files = 0
    fixed_files = 0
    
    print("[*] Starting HTML redirect fixes...\n")
    
    # Walk through all HTML files in templates directory
    for root, dirs, files in os.walk(templates_dir):
        for file in files:
            if file.endswith('.html'):
                filepath = os.path.join(root, file)
                total_files += 1
                if fix_file(filepath):
                    fixed_files += 1
    
    print(f"\n[*] Complete! Fixed {fixed_files} out of {total_files} HTML files")

if __name__ == '__main__':
    main()
