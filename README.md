# WordPress to Static Blog Generator

Convert your WordPress blog database into secure, fast static HTML pages. No more PHP vulnerabilities or database exploits!

## Why Static?

- **🔒 Security**: No PHP execution, no database queries, no attack surface
- **⚡ Speed**: Static files are incredibly fast to serve
- **💰 Cost**: Host anywhere (GitHub Pages, Netlify, S3, etc.) for free or cheap
- **🛡️ Resilience**: No moving parts, less that can break
- **📦 Portability**: Easy to move, backup, and version control

## Features

- ✅ Converts WordPress posts and pages to static HTML
- ✅ Preserves WordPress permalink structure (URL rewrites)
- ✅ Preserves categories and tags
- ✅ Generates archive pages for categories and tags
- ✅ Creates RSS feed
- ✅ Generates XML sitemap
- ✅ Pagination support
- ✅ Clean URLs without .html extensions
- ✅ Server configs (.htaccess, nginx, Netlify)
- ✅ Clean, responsive design
- ✅ SEO-friendly output
- ✅ **Custom templates support** - Use your own theme/design

## Custom Templates

This generator supports custom templates, allowing you to preserve your WordPress theme design or create entirely new layouts.

To create your own custom template:
1. Copy the `templates/` folder to `templates-yoursite/`
2. Customize the HTML and CSS to match your design
3. Set `"template_dir": "templates-yoursite"` in config.json
4. Run the generator

## Prerequisites

- Python 3.8 or higher
- Access to WordPress MySQL database
- MySQL/MariaDB running and accessible

## Installation

1. **Clone or download this repository**

2. **Install Python dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure database connection**
   
   Copy the example configuration:
   ```bash
   cp config.example.json config.json
   ```
   
   Edit `config.json` with your WordPress database credentials and uploads path:
   ```json
   {
     "database": {
       "host": "localhost",
       "user": "your_db_user",
       "password": "your_db_password",
       "database": "your_wordpress_db"
     },
     "site": {
       "title": "My Blog",
       "tagline": "A secure static blog",
       "description": "Stories, thoughts and ideas",
       "base_url": "",
       "year": 2026,
       "build_date": "(auto-set by generator)",
       "google_analytics_id": "G-XXXXXXXXXX"
     },
     "output_dir": "public",
     "posts_per_page": 10,
     "wordpress_uploads_path": "/path/to/wordpress/wp-content/uploads",
     "permalink_structure": "wordpress",
     "template_dir": "templates"
   }
   ```
   
   **Template Directory:** Set `"template_dir"` to use custom templates (e.g., `"templates-custom"` for a custom theme). Defaults to `"templates"`.
   
   **Permalink Structure:** Set to `"wordpress"` to preserve your WordPress URLs, or use `"default"` for simple .html files. See [PERMALINKS.md](PERMALINKS.md) for details.
   
   **Google Analytics:** Add your Google Analytics 4 measurement ID (starts with `G-` or `UA-` for Universal Analytics) to enable tracking. Leave empty to disable.
   
   **Need help finding your WordPress installation?** Run:
   ```bash
   python3 find-wordpress.py
   ```
   This helper script will search for WordPress installations and show you the paths to use.

## Usage

### Basic Generation

Run the generator to create your static site:

```bash
python generate.py
```

This will:
1. Connect to your WordPress database
2. Extract all posts, pages, categories, and tags
3. Generate static HTML files in the `public/` directory
4. Create RSS feed and sitemap
5. Generate server configs (.htaccess, nginx.conf, etc.)

### Custom Configuration

Use a different config file:

```bash
python generate.py --config my-config.json
```

### Output Structure

**With default permalink structure (`"permalink_structure": "default"`):**

```
public/
├── index.html              # Homepage with latest posts
├── page-2.html            # Pagination pages
├── feed.xml               # RSS feed
├── sitemap.xml            # XML sitemap
├── .htaccess              # Apache config (auto-generated)
├── nginx.conf             # Nginx config (auto-generated)
├── _redirects             # Netlify redirects (auto-generated)
├── netlify.toml           # Netlify config (auto-generated)
├── posts/
│   ├── my-first-post.html
│   └── another-post.html
├── pages/
│   ├── about.html
│   └── contact.html
├── categories/
│   ├── technology.html
│   └── travel.html
├── tags/
│   ├── python.html
│   └── security.html
├── wp-content/
│   └── uploads/           # WordPress images (auto-copied)
│       ├── 2024/
│       │   ├── 01/
│       │   └── 02/
│       ├── 2025/
│       └── 2026/
└── assets/
    └── css/
        └── style.css
```

**With WordPress/clean permalink structures (`"permalink_structure": "wordpress"`):**

Posts and pages are created with clean URLs in their own directories:
```
public/
├── index.html
├── 2024/01/15/my-post/index.html     ← Post with date structure
├── about/index.html                  ← Page with clean URL
├── contact/index.html
├── categories/technology.html
└── ...
```

See [PERMALINKS.md](PERMALINKS.md) for details on URL structures.

## Customization

### URL Structure & Permalinks

Preserve your WordPress permalink structure! See [PERMALINKS.md](PERMALINKS.md) for complete guide.

**Quick config:**
```json
{
  "permalink_structure": "wordpress"  // Auto-detect WordPress URLs
}
```

Options: `"wordpress"`, `"date"`, `"postname"`, `"default"`

### Styling

Edit `assets/css/style.css` to customize the appearance. CSS variables make it easy to change colors:

```css
:root {
    --primary-color: #2c3e50;
    --secondary-color: #3498db;
    --text-color: #333;
    /* ... */
}
```

### Google Analytics

Add tracking to your static site:

1. **Get your Google Analytics ID:**
   - Sign up at [analytics.google.com](https://analytics.google.com)
   - Create a GA4 property
   - Copy your Measurement ID (starts with `G-`)

2. **Add to config.json:**
   ```json
   {
     "site": {
       "google_analytics_id": "G-XXXXXXXXXX"
     }
   }
   ```

3. **Regenerate site:**
   ```bash
   python3 generate.py
   ```

The Google Analytics tracking code will be automatically included on all pages.

**Privacy Notes:**
- Only loads if `google_analytics_id` is configured
- Consider adding a cookie consent banner for GDPR compliance
- For privacy-focused alternative, see [Plausible](https://plausible.io) or [Fathom](https://usefathom.com)
- Full documentation: [ANALYTICS.md](ANALYTICS.md)

### Templates

Templates are in the `templates/` directory using Jinja2:

- `base.html` - Base layout
- `index.html` - Homepage
- `post.html` - Single post
- `page.html` - Single page
- `category.html` - Category archive
- `tag.html` - Tag archive
- `rss.xml` - RSS feed
- `sitemap.xml` - Sitemap

Modify these to change the HTML structure and layout.

### Adding Custom Pages

To add custom static pages (like About or Contact):

1. Create the page in WordPress
2. Run the generator
3. The page will appear in `public/pages/`

Update the navigation in `templates/base.html` to link to your pages.

## Deployment

### GitHub Pages

1. Push the `public/` directory to a GitHub repository
2. Enable GitHub Pages in repository settings
3. Set source to the branch containing `public/`

### Netlify

1. Create a new site from Git
2. Set build command: `python generate.py`
3. Set publish directory: `public`

### AWS S3

```bash
aws s3 sync public/ s3://your-bucket-name/ --delete
```

### Any Static Host

Simply upload the contents of `public/` to any web server or CDN.

## Scheduling Updates

### Cron Job (Linux/macOS)

Add to crontab to regenerate daily at 2 AM:

```bash
0 2 * * * cd /path/to/wp-static && python generate.py
```

### GitHub Actions

Create `.github/workflows/generate.yml`:

```yaml
name: Generate Static Site
on:
  schedule:
    - cron: '0 2 * * *'  # Daily at 2 AM
  workflow_dispatch:

jobs:
  generate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: '3.9'
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Generate site
        run: python generate.py
      - name: Deploy
        # Add your deployment step here
```

## Migrating from WordPress

### Full Migration

1. **Keep WordPress running** for the initial generation
2. **Run the generator** to create static files
3. **Test the static site** locally or on a staging server
4. **Update DNS** to point to your static host
5. **Archive or shutdown** WordPress once confirmed working

### Hybrid Approach

- Keep WordPress for authoring content
- Set up automatic or manual regeneration
- WordPress becomes your CMS, static site is public-facing

### Image Handling

The generator automatically copies WordPress uploads if configured:

**Option 1: Automatic Copy (Recommended)**

Add the path to your WordPress uploads directory in `config.json`:

```json
{
  "wordpress_uploads_path": "/var/www/html/wordpress/wp-content/uploads"
}
```

The generator will copy all images to `public/wp-content/uploads/` maintaining the same URL structure. Images will work automatically.

**Option 2: Manual Copy**

Copy the uploads directory yourself:
```bash
cp -r /path/to/wordpress/wp-content/uploads public/wp-content/uploads
```

**Option 3: Use Full URLs**

If your WordPress images already use full URLs (like `https://example.com/wp-content/uploads/...`), they'll continue to work without copying.

**Option 4: CDN Migration**

1. Upload images to a CDN (Cloudinary, ImageKit, etc.)
2. Update image URLs in WordPress before generating
3. Or use search-replace on generated HTML files

## Troubleshooting

### Database Connection Failed

- Verify database credentials in `config.json`
- Ensure MySQL is running
- Check if user has necessary permissions
- Try connecting with `mysql` command line to test

### Missing Templates Error

- Ensure `templates/` directory exists
- Verify all template files are present
- Check file permissions

### No Posts Generated

- Confirm posts are published (not draft) in WordPress
- Check `wp_posts` table has data
- Verify database prefix (default is `wp_`, might be different)

### Broken Images

- Use absolute URLs for images in WordPress
- Or copy the `wp-content/uploads/` directory to `public/uploads/`
- Update `config.json` base_url if using a subdirectory

## Security Best Practices

1. **Never commit `config.json`** with real credentials (it's in `.gitignore`)
2. **Use read-only database user** for the generator
3. **Restrict database access** to only necessary IPs
4. **Regular updates**: Regenerate when WordPress is updated
5. **HTTPS**: Always serve static site over HTTPS

## Advanced Configuration

### Custom Database Prefix

If your WordPress uses a custom prefix (not `wp_`), edit the SQL queries in `generate.py`:

```python
# Change wp_posts to your_prefix_posts
query = "SELECT ... FROM your_prefix_posts ..."
```

### Multiple Sites

Create separate config files:

```bash
python generate.py --config site1-config.json
python generate.py --config site2-config.json
```

### Custom Post Types

To include custom post types, modify the query in `get_posts()`:

```python
WHERE p.post_status = 'publish' 
AND p.post_type IN ('post', 'your_custom_type')
```

## Performance

For large blogs (1000+ posts):

- Generation typically takes 1-5 minutes
- Static site serves in milliseconds
- Consider CDN for even faster delivery
- Enable gzip/brotli compression on your host

## Author

**Wan Leung Wong**
- Email: me at wanleung dot com
- GitHub: [https://github.com/wanleung](https://github.com/wanleung)

## License

Copyright (C) 2026 Wan Leung Wong

This program is free software: you can redistribute it and/or modify it under the terms of the GNU General Public License as published by the Free Software Foundation, either version 3 of the License, or (at your option) any later version.

See [LICENSE](LICENSE) for the full license text.

## Contributing

Contributions welcome! Feel free to:

- Report bugs
- Suggest features
- Submit pull requests
- Improve documentation

## Support

For issues and questions:

1. Check this README and [FAQ.md](FAQ.md)
2. Review the troubleshooting section
3. Open an issue with details about your setup

### Common Questions

- **How do I preserve WordPress URLs?** See [PERMALINKS.md](PERMALINKS.md)
- **How do I add Google Analytics?** See [ANALYTICS.md](ANALYTICS.md) or [FAQ.md](FAQ.md#how-do-i-add-google-analytics)
- **Trailing slash 301 redirects?** See [TRAILING-SLASH.md](TRAILING-SLASH.md)
- **Where do images go?** See [FAQ.md](FAQ.md#where-do-i-put-my-wordpress-images)
- **Images not showing?** See [FAQ.md](FAQ.md#images-arent-showing)
- **Large media library?** See [FAQ.md](FAQ.md#migrating-large-media-libraries-to-cdn)
- **Clean URLs vs .html?** See [PERMALINKS.md](PERMALINKS.md#clean-urls-no-html-extension)

---

**Made with ❤️ to free WordPress blogs from security concerns**
