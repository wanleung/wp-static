#!/usr/bin/env python3
"""
WordPress to Static Blog Generator
Converts a WordPress database into static HTML pages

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

import mysql.connector
import os
import shutil
from datetime import datetime
from pathlib import Path
from jinja2 import Environment, FileSystemLoader
import json
import re
from urllib.parse import quote
import argparse


class WordPressStaticGenerator:
    def __init__(self, config_file='config.json'):
        """Initialize the generator with configuration"""
        with open(config_file, 'r') as f:
            self.config = json.load(f)
        
        self.db_config = self.config['database']
        self.site_config = self.config['site']
        # Set build_date to current time
        self.site_config['build_date'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        # Set current year for copyright
        self.site_config['current_year'] = datetime.now().year
        self.output_dir = Path(self.config['output_dir'])
        
        # Permalink structure
        self.permalink_structure = self.config.get('permalink_structure', 'default')
        
        # Template directory
        self.template_dir = self.config.get('template_dir', 'templates')
        
        # Setup Jinja2 template environment
        self.template_env = Environment(
            loader=FileSystemLoader(self.template_dir),
            autoescape=True
        )
        
        # Add custom filters
        self.template_env.filters['format_date'] = self.format_date
        self.template_env.filters['excerpt'] = self.create_excerpt
        self.template_env.filters['post_url'] = self.get_post_url
        self.template_env.filters['page_url'] = self.get_page_url
        self.template_env.filters['urlencode'] = self.url_encode
        
        self.connection = None
        self.wp_permalink_structure = None
    
    def connect_db(self):
        """Connect to WordPress database"""
        try:
            self.connection = mysql.connector.connect(
                host=self.db_config['host'],
                user=self.db_config['user'],
                password=self.db_config['password'],
                database=self.db_config['database'],
                charset='utf8mb4'
            )
            print(f"✓ Connected to database: {self.db_config['database']}")
            
            # Get WordPress permalink structure
            if self.permalink_structure == 'wordpress':
                self.wp_permalink_structure = self.get_wp_permalink_structure()
                print(f"✓ Using WordPress permalink structure: {self.wp_permalink_structure}")
            
        except mysql.connector.Error as err:
            print(f"✗ Database connection failed: {err}")
            raise
    
    def close_db(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
    
    def get_wp_permalink_structure(self):
        """Get permalink structure from WordPress options"""
        cursor = self.connection.cursor()
        query = "SELECT option_value FROM wp_options WHERE option_name = 'permalink_structure'"
        cursor.execute(query)
        result = cursor.fetchone()
        cursor.close()
        
        if result and result[0]:
            return result[0]
        return '/%postname%/'  # Default
    
    def get_post_url(self, post):
        """Generate post URL based on permalink structure"""
        if self.permalink_structure == 'default':
            return f"{self.site_config.get('base_url', '')}/posts/{post['slug']}.html"
        
        elif self.permalink_structure == 'wordpress' and self.wp_permalink_structure:
            # Parse WordPress permalink structure
            url = self.wp_permalink_structure
            
            # Replace tokens
            url = url.replace('%year%', post['date'].strftime('%Y'))
            url = url.replace('%monthnum%', post['date'].strftime('%m'))
            url = url.replace('%day%', post['date'].strftime('%d'))
            url = url.replace('%hour%', post['date'].strftime('%H'))
            url = url.replace('%minute%', post['date'].strftime('%M'))
            url = url.replace('%second%', post['date'].strftime('%S'))
            url = url.replace('%postname%', post['slug'])
            url = url.replace('%post_id%', str(post['id']))
            url = url.replace('%category%', post['categories'][0]['slug'] if post.get('categories') else 'uncategorized')
            url = url.replace('%author%', post.get('author', '').lower().replace(' ', '-'))
            
            # Remove leading/trailing slashes for consistency
            url = url.strip('/')
            return f"{self.site_config.get('base_url', '')}/{url}"
        
        elif self.permalink_structure == 'date':
            return f"{self.site_config.get('base_url', '')}/{post['date'].strftime('%Y/%m/%d')}/{post['slug']}"
        
        elif self.permalink_structure == 'postname':
            return f"{self.site_config.get('base_url', '')}/{post['slug']}"
        
        else:
            return f"{self.site_config.get('base_url', '')}/posts/{post['slug']}.html"
    
    def get_post_file_path(self, post):
        """Get the file system path for a post"""
        if self.permalink_structure == 'default':
            return self.output_dir / 'posts' / f"{post['slug']}.html"
        
        elif self.permalink_structure == 'wordpress' and self.wp_permalink_structure:
            # Create directory structure based on permalink
            url_path = self.get_post_url(post)
            # Remove base_url if present
            if self.site_config.get('base_url'):
                url_path = url_path.replace(self.site_config['base_url'], '')
            url_path = url_path.strip('/')
            
            # Create directory and index.html for clean URLs
            post_dir = self.output_dir / url_path
            post_dir.mkdir(parents=True, exist_ok=True)
            return post_dir / 'index.html'
        
        elif self.permalink_structure == 'date':
            year = post['date'].strftime('%Y')
            month = post['date'].strftime('%m')
            day = post['date'].strftime('%d')
            post_dir = self.output_dir / year / month / day / post['slug']
            post_dir.mkdir(parents=True, exist_ok=True)
            return post_dir / 'index.html'
        
        elif self.permalink_structure == 'postname':
            post_dir = self.output_dir / post['slug']
            post_dir.mkdir(parents=True, exist_ok=True)
            return post_dir / 'index.html'
        
        else:
            return self.output_dir / 'posts' / f"{post['slug']}.html"
    
    def get_page_url(self, page):
        """Generate page URL"""
        if self.permalink_structure == 'default':
            return f"{self.site_config.get('base_url', '')}/pages/{page['slug']}.html"
        else:
            # Clean URLs for pages
            return f"{self.site_config.get('base_url', '')}/{page['slug']}"
    
    def get_page_file_path(self, page):
        """Get the file system path for a page"""
        if self.permalink_structure == 'default':
            return self.output_dir / 'pages' / f"{page['slug']}.html"
        else:
            # Create clean URL structure for pages
            page_dir = self.output_dir / page['slug']
            page_dir.mkdir(parents=True, exist_ok=True)
            return page_dir / 'index.html'
    
    def get_posts(self):
        """Retrieve all published posts from WordPress"""
        cursor = self.connection.cursor(dictionary=True)
        query = """
            SELECT 
                p.ID as id,
                p.post_title as title,
                p.post_content as content,
                p.post_excerpt as excerpt,
                p.post_name as slug,
                p.post_date as date,
                p.post_modified as modified,
                u.display_name as author
            FROM wp_posts p
            LEFT JOIN wp_users u ON p.post_author = u.ID
            WHERE p.post_status = 'publish' 
            AND p.post_type = 'post'
            ORDER BY p.post_date DESC
        """
        cursor.execute(query)
        posts = cursor.fetchall()
        
        # Get categories and tags for each post
        for post in posts:
            post['categories'] = self.get_post_categories(post['id'])
            post['tags'] = self.get_post_tags(post['id'])
            post['featured_image'] = self.extract_first_image(post['content'])
        
        cursor.close()
        print(f"✓ Retrieved {len(posts)} posts")
        return posts
    
    def get_pages(self):
        """Retrieve all published pages from WordPress"""
        cursor = self.connection.cursor(dictionary=True)
        query = """
            SELECT 
                p.ID as id,
                p.post_title as title,
                p.post_content as content,
                p.post_name as slug,
                p.post_date as date,
                p.post_modified as modified
            FROM wp_posts p
            WHERE p.post_status = 'publish' 
            AND p.post_type = 'page'
            ORDER BY p.post_title ASC
        """
        cursor.execute(query)
        pages = cursor.fetchall()
        
        # Filter out excluded pages based on config
        excluded_pages = self.config.get('excluded_pages', [])
        if excluded_pages:
            original_count = len(pages)
            pages = [page for page in pages if page['slug'] not in excluded_pages]
            excluded_count = original_count - len(pages)
            if excluded_count > 0:
                print(f"  ⊝ Excluded {excluded_count} pages: {', '.join(excluded_pages)}")
        
        # Extract featured image from content
        for page in pages:
            page['featured_image'] = self.extract_first_image(page['content'])
        
        cursor.close()
        print(f"✓ Retrieved {len(pages)} pages")
        return pages
    
    def get_post_categories(self, post_id):
        """Get categories for a specific post"""
        cursor = self.connection.cursor(dictionary=True)
        query = """
            SELECT t.name, t.slug
            FROM wp_terms t
            INNER JOIN wp_term_taxonomy tt ON t.term_id = tt.term_id
            INNER JOIN wp_term_relationships tr ON tt.term_taxonomy_id = tr.term_taxonomy_id
            WHERE tr.object_id = %s AND tt.taxonomy = 'category'
        """
        cursor.execute(query, (post_id,))
        categories = cursor.fetchall()
        cursor.close()
        return categories
    
    def get_post_tags(self, post_id):
        """Get tags for a specific post"""
        cursor = self.connection.cursor(dictionary=True)
        query = """
            SELECT t.name, t.slug
            FROM wp_terms t
            INNER JOIN wp_term_taxonomy tt ON t.term_id = tt.term_id
            INNER JOIN wp_term_relationships tr ON tt.term_taxonomy_id = tr.term_taxonomy_id
            WHERE tr.object_id = %s AND tt.taxonomy = 'post_tag'
        """
        cursor.execute(query, (post_id,))
        tags = cursor.fetchall()
        cursor.close()
        return tags
    
    def get_all_categories(self):
        """Get all categories with post counts"""
        cursor = self.connection.cursor(dictionary=True)
        query = """
            SELECT 
                t.name,
                t.slug,
                tt.description,
                tt.count
            FROM wp_terms t
            INNER JOIN wp_term_taxonomy tt ON t.term_id = tt.term_id
            WHERE tt.taxonomy = 'category' AND tt.count > 0
            ORDER BY t.name ASC
        """
        cursor.execute(query)
        categories = cursor.fetchall()
        cursor.close()
        return categories
    
    def get_all_tags(self):
        """Get all tags with post counts"""
        cursor = self.connection.cursor(dictionary=True)
        query = """
            SELECT 
                t.name,
                t.slug,
                tt.count
            FROM wp_terms t
            INNER JOIN wp_term_taxonomy tt ON t.term_id = tt.term_id
            WHERE tt.taxonomy = 'post_tag' AND tt.count > 0
            ORDER BY t.name ASC
        """
        cursor.execute(query)
        tags = cursor.fetchall()
        cursor.close()
        return tags
    
    def format_date(self, date, format_str='%B %d, %Y'):
        """Format datetime object to string"""
        if isinstance(date, datetime):
            return date.strftime(format_str)
        return str(date)
    
    def create_excerpt(self, content, length=200):
        """Create excerpt from content"""
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', content)
        # Remove extra whitespace
        text = ' '.join(text.split())
        # Truncate
        if len(text) > length:
            text = text[:length].rsplit(' ', 1)[0] + '...'
        return text
    
    def extract_first_image(self, content):
        """Extract the first image URL from post content"""
        if not content:
            return None
        
        # Try to find img tags
        img_match = re.search(r'<img[^>]+src=["\']([^"\']+)["\']', content)
        if img_match:
            return img_match.group(1)
        
        return None
    
    def url_encode(self, text):
        """URL encode text for use in URLs (handles Chinese and special characters)"""
        if not text:
            return ''
        return quote(str(text), safe='')
    
    def sanitize_filename(self, filename):
        """Sanitize filename for filesystem"""
        return re.sub(r'[^\w\s-]', '', filename).strip().lower()
    
    def get_posts_by_year(self, posts):
        """Organize posts by year for archive widget"""
        posts_by_year = {}
        for post in posts:
            year = post['date'].year
            if year not in posts_by_year:
                posts_by_year[year] = []
            posts_by_year[year].append(post)
        
        # Sort years in descending order and return as list of tuples
        return sorted(posts_by_year.items(), key=lambda x: x[0], reverse=True)
    
    def prepare_sidebar_data(self, posts, pages, categories, tags):
        """Prepare data for sidebar widgets"""
        return {
            'pages': pages,
            'categories': categories,
            'tags': tags,
            'posts_by_year': self.get_posts_by_year(posts)
        }
    
    def prepare_output_dir(self):
        """Create output directory structure"""
        # Remove existing output and recreate
        if self.output_dir.exists():
            shutil.rmtree(self.output_dir)
        
        # Create directories
        self.output_dir.mkdir(parents=True)
        
        # Only create 'posts' and 'pages' dirs for default permalink structure
        if self.permalink_structure == 'default':
            (self.output_dir / 'posts').mkdir()
            (self.output_dir / 'pages').mkdir()
        
        (self.output_dir / 'categories').mkdir()
        (self.output_dir / 'tags').mkdir()
        (self.output_dir / 'assets').mkdir()
        (self.output_dir / 'assets' / 'css').mkdir()
        
        print(f"✓ Created output directory: {self.output_dir}")
    
    def copy_static_assets(self):
        """Copy static assets (CSS, JS, images)"""
        assets_src = Path('assets')
        if assets_src.exists():
            shutil.copytree(
                assets_src, 
                self.output_dir / 'assets',
                dirs_exist_ok=True
            )
            print("✓ Copied static assets")
    
    def copy_wordpress_uploads(self):
        """Copy WordPress uploads directory (images, media files)"""
        uploads_path = self.config.get('wordpress_uploads_path')
        
        if not uploads_path:
            print("ℹ️  No WordPress uploads path configured (optional)")
            return
        
        uploads_src = Path(uploads_path)
        
        if not uploads_src.exists():
            print(f"⚠️  WordPress uploads directory not found: {uploads_src}")
            print("   Skipping uploads copy. Images may not display.")
            return
        
        # Create wp-content/uploads structure in output
        uploads_dest = self.output_dir / 'wp-content' / 'uploads'
        
        try:
            shutil.copytree(uploads_src, uploads_dest, dirs_exist_ok=True)
            
            # Count files copied
            file_count = sum(1 for _ in uploads_dest.rglob('*') if _.is_file())
            
            # Calculate size
            total_size = sum(f.stat().st_size for f in uploads_dest.rglob('*') if f.is_file())
            size_mb = total_size / (1024 * 1024)
            
            print(f"✓ Copied WordPress uploads: {file_count} files ({size_mb:.1f} MB)")
        except Exception as e:
            print(f"⚠️  Error copying uploads: {e}")
    
    def generate_post_pages(self, posts, sidebar_data):
        """Generate individual post pages"""
        template = self.template_env.get_template('post.html')
        
        for post in posts:
            html = template.render(
                post=post,
                site=self.site_config,
                post_url=self.get_post_url(post),
                sidebar=sidebar_data
            )
            
            output_file = self.get_post_file_path(post)
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html)
        
        print(f"✓ Generated {len(posts)} post pages")
    
    def generate_page_pages(self, pages, sidebar_data):
        """Generate individual page pages"""
        template = self.template_env.get_template('page.html')
        
        for page in pages:
            html = template.render(
                page=page,
                site=self.site_config,
                page_url=self.get_page_url(page),
                sidebar=sidebar_data
            )
            
            output_file = self.get_page_file_path(page)
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html)
        
        print(f"✓ Generated {len(pages)} page pages")
    
    def generate_index(self, posts, sidebar_data):
        """Generate index page with latest posts"""
        template = self.template_env.get_template('index.html')
        
        # Get posts per page from config
        posts_per_page = self.config.get('posts_per_page', 10)
        
        # Generate paginated index pages
        total_pages = (len(posts) + posts_per_page - 1) // posts_per_page
        
        for page_num in range(total_pages):
            start_idx = page_num * posts_per_page
            end_idx = start_idx + posts_per_page
            page_posts = posts[start_idx:end_idx]
            
            html = template.render(
                posts=page_posts,
                site=self.site_config,
                current_page=page_num + 1,
                total_pages=total_pages,
                sidebar=sidebar_data
            )
            
            if page_num == 0:
                output_file = self.output_dir / 'index.html'
            else:
                output_file = self.output_dir / f'page-{page_num + 1}.html'
            
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html)
        
        print(f"✓ Generated index pages ({total_pages} pages)")
    
    def generate_category_pages(self, posts, categories, sidebar_data):
        """Generate category archive pages"""
        template = self.template_env.get_template('category.html')
        
        for category in categories:
            # Filter posts by category
            category_posts = [
                post for post in posts
                if any(cat['slug'] == category['slug'] for cat in post['categories'])
            ]
            
            html = template.render(
                category=category,
                posts=category_posts,
                site=self.site_config,
                sidebar=sidebar_data
            )
            
            # Use URL-encoded slug for filename to match links
            safe_slug = quote(category['slug'], safe='')
            output_file = self.output_dir / 'categories' / f"{safe_slug}.html"
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html)
        
        print(f"✓ Generated {len(categories)} category pages")
    
    def generate_tag_pages(self, posts, tags, sidebar_data):
        """Generate tag archive pages"""
        template = self.template_env.get_template('tag.html')
        
        for tag in tags:
            # Filter posts by tag
            tag_posts = [
                post for post in posts
                if any(t['slug'] == tag['slug'] for t in post['tags'])
            ]
            
            html = template.render(
                tag=tag,
                posts=tag_posts,
                site=self.site_config,
                sidebar=sidebar_data
            )
            
            # Use URL-encoded slug for filename to match links
            safe_slug = quote(tag['slug'], safe='')
            output_file = self.output_dir / 'tags' / f"{safe_slug}.html"
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(html)
        
        print(f"✓ Generated {len(tags)} tag pages")
    
    def generate_rss_feed(self, posts):
        """Generate RSS feed"""
        template = self.template_env.get_template('rss.xml')
        
        # Get latest 20 posts for feed
        feed_posts = posts[:20]
        
        xml = template.render(
            posts=feed_posts,
            site=self.site_config,
            build_date=datetime.now()
        )
        
        output_file = self.output_dir / 'feed.xml'
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(xml)
        
        print("✓ Generated RSS feed")
    
    def generate_sitemap(self, posts, pages):
        """Generate XML sitemap"""
        template = self.template_env.get_template('sitemap.xml')
        
        # Add post URLs
        for post in posts:
            post['url'] = self.get_post_url(post)
        
        # Add page URLs
        for page in pages:
            page['url'] = self.get_page_url(page)
        
        xml = template.render(
            posts=posts,
            pages=pages,
            site=self.site_config
        )
        
        output_file = self.output_dir / 'sitemap.xml'
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(xml)
        
        print("✓ Generated sitemap")
    
    def generate_htaccess(self):
        """Generate .htaccess for Apache servers"""
        if self.permalink_structure == 'default':
            return  # No rewrite needed for .html files
        
        htaccess_content = """# Generated by WordPress Static Blog Generator
# Enable clean URLs without .html extension and handle trailing slashes

RewriteEngine On
RewriteBase /

# Disable automatic directory slash redirect
DirectorySlash Off

# Handle clean URLs without trailing slashes - serve index.html from directories
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME}/index.html -f
RewriteRule ^(.+?)/?$ $1/index.html [L]

# Remove .html extension for files
RewriteCond %{REQUEST_FILENAME} !-f
RewriteCond %{REQUEST_FILENAME} !-d
RewriteCond %{REQUEST_FILENAME}.html -f
RewriteRule ^(.+)$ $1.html [L,QSA]

# Redirect .html to clean URL
RewriteCond %{THE_REQUEST} ^[A-Z]{3,}\s([^.]+)\.html [NC]
RewriteRule ^ %1 [R=301,L]

# Explicitly handle index.html
DirectoryIndex index.html

# Security headers
<IfModule mod_headers.c>
    Header set X-Content-Type-Options "nosniff"
    Header set X-Frame-Options "SAMEORIGIN"
    Header set X-XSS-Protection "1; mode=block"
</IfModule>

# Compression
<IfModule mod_deflate.c>
    AddOutputFilterByType DEFLATE text/html text/plain text/xml text/css text/javascript application/javascript
</IfModule>

# Browser caching
<IfModule mod_expires.c>
    ExpiresActive On
    ExpiresByType image/jpg "access plus 1 year"
    ExpiresByType image/jpeg "access plus 1 year"
    ExpiresByType image/gif "access plus 1 year"
    ExpiresByType image/png "access plus 1 year"
    ExpiresByType text/css "access plus 1 month"
    ExpiresByType application/javascript "access plus 1 month"
</IfModule>
"""
        
        output_file = self.output_dir / '.htaccess'
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(htaccess_content)
        
        print("✓ Generated .htaccess")
    
    def generate_nginx_config(self):
        """Generate nginx configuration snippet"""
        nginx_content = f"""# Generated by WordPress Static Blog Generator
# Add this to your nginx server block

location / {{
    # Handle clean URLs - try file, directory without slash, directory with slash, .html file
    try_files $uri $uri/index.html $uri/ $uri.html =404;
}}

# Remove .html extension from URLs
if ($request_uri ~ ^\/(.+)\\.html$) {{
    return 301 /$1;
}}

# Prevent trailing slash redirects for directories
# This allows both /about and /about/ to work without redirect

# Security headers
add_header X-Content-Type-Options "nosniff" always;
add_header X-Frame-Options "SAMEORIGIN" always;
add_header X-XSS-Protection "1; mode=block" always;

# Gzip compression
gzip on;
gzip_types text/plain text/css text/xml text/javascript application/javascript application/xml+rss;

# Browser caching
location ~* \\.(jpg|jpeg|png|gif|ico|css|js)$ {{
    expires 1y;
    add_header Cache-Control "public, immutable";
}}
"""
        
        output_file = self.output_dir / 'nginx.conf'
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(nginx_content)
        
        print("✓ Generated nginx.conf")
    
    def generate_netlify_config(self):
        """Generate _redirects file for Netlify"""
        redirects_content = """# Generated by WordPress Static Blog Generator
# Netlify redirects and rewrites

# Handle .html files accessed without extension (redirect)
/*.html  /:splat  301

# Clean URLs - try directory index first, then fall back to .html
/*  /:splat/index.html  200
/*  /:splat.html  200

# Security headers
/*
  X-Content-Type-Options: nosniff
  X-Frame-Options: SAMEORIGIN
  X-XSS-Protection: 1; mode=block
"""
        
        output_file = self.output_dir / '_redirects'
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(redirects_content)
        
        # Also create netlify.toml
        toml_content = """# Generated by WordPress Static Blog Generator

[build]
  publish = "."

# Prevent automatic trailing slash redirects
[build.processing]
  skip_processing = false

[[headers]]
  for = "/*"
  [headers.values]
    X-Content-Type-Options = "nosniff"
    X-Frame-Options = "SAMEORIGIN"
    X-XSS-Protection = "1; mode=block"

[[headers]]
  for = "/assets/*"
  [headers.values]
    Cache-Control = "public, max-age=31536000, immutable"

# Redirect .html to clean URLs
[[redirects]]
  from = "/*.html"
  to = "/:splat"
  status = 301
  force = true
"""
        
        output_file = self.output_dir / 'netlify.toml'
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(toml_content)
        
        print("✓ Generated Netlify config (_redirects, netlify.toml)")
    
    def generate(self):
        """Main generation process"""
        print("\n=== WordPress Static Blog Generator ===\n")
        
        # Connect to database
        self.connect_db()
        
        try:
            # Fetch data
            posts = self.get_posts()
            pages = self.get_pages()
            categories = self.get_all_categories()
            tags = self.get_all_tags()
            
            # Prepare sidebar data for all pages
            sidebar_data = self.prepare_sidebar_data(posts, pages, categories, tags)
            
            # Prepare output
            self.prepare_output_dir()
            
            # Generate pages
            self.generate_index(posts, sidebar_data)
            self.generate_post_pages(posts, sidebar_data)
            self.generate_page_pages(pages, sidebar_data)
            self.generate_category_pages(posts, categories, sidebar_data)
            self.generate_tag_pages(posts, tags, sidebar_data)
            self.generate_rss_feed(posts)
            self.generate_sitemap(posts, pages)
            
            # Copy static assets
            self.copy_static_assets()
            
            # Copy WordPress uploads (images, media)
            self.copy_wordpress_uploads()
            
            # Generate server configuration files
            self.generate_htaccess()
            self.generate_nginx_config()
            self.generate_netlify_config()
            
            print(f"\n✓ Static site generated successfully!")
            print(f"  Output directory: {self.output_dir.absolute()}")
            print(f"  Total posts: {len(posts)}")
            print(f"  Total pages: {len(pages)}")
            print(f"  Categories: {len(categories)}")
            print(f"  Tags: {len(tags)}")
            
        finally:
            self.close_db()


def main():
    parser = argparse.ArgumentParser(
        description='Generate static blog from WordPress database'
    )
    parser.add_argument(
        '--config',
        default='config.json',
        help='Configuration file (default: config.json)'
    )
    
    args = parser.parse_args()
    
    try:
        generator = WordPressStaticGenerator(args.config)
        generator.generate()
    except FileNotFoundError as e:
        print(f"✗ Error: {e}")
        print("  Make sure config.json exists and templates are in place.")
    except Exception as e:
        print(f"✗ Error: {e}")
        raise


if __name__ == '__main__':
    main()
