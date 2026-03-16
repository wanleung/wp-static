# Quick Start Guide

Get your static blog up and running in 5 minutes!

## Step 1: Install Dependencies

```bash
pip3 install -r requirements.txt
```

Or use the setup script:
```bash
./setup.sh
```

## Step 2: Configure Database

Edit `config.json` with your WordPress database credentials:

```json
{
  "database": {
    "host": "localhost",
    "user": "your_wp_user",
    "password": "your_wp_password",
    "database": "your_wp_database"
  },
  "site": {
    "title": "My Blog",
    "google_analytics_id": "G-XXXXXXXXXX"
  },
  "wordpress_uploads_path": "/path/to/wordpress/wp-content/uploads",
  "permalink_structure": "wordpress"
}
```

💡 **Tip**: Your WordPress database credentials are in `wp-config.php` in your WordPress installation:
- `DB_NAME` → database
- `DB_USER` → user
- `DB_PASSWORD` → password
- `DB_HOST` → host

📁 **Images**: Set `wordpress_uploads_path` to your WordPress `wp-content/uploads` directory (where images and media files are stored). The generator will automatically copy them to `public/wp-content/uploads/` so all images display correctly.

🔗 **URLs**: Set `permalink_structure` to `"wordpress"` to preserve your WordPress URLs (like `/2024/01/my-post/`) or `"default"` for simple .html files. See [PERMALINKS.md](PERMALINKS.md) for more options.

📊 **Analytics** (Optional): Add your Google Analytics Measurement ID (e.g., `G-XXXXXXXXXX`) to enable visitor tracking. Leave empty to disable.

**Can't find your uploads directory?** Run:
```bash
python3 find-wordpress.py
```

## Step 3: Generate Your Static Site

```bash
python3 generate.py
```

## Step 4: View Your Site

Open `public/index.html` in your browser:

```bash
open public/index.html  # macOS
xdg-open public/index.html  # Linux
start public/index.html  # Windows
```

Or start a local web server:

```bash
cd public
python3 -m http.server 8000
```

Then visit: http://localhost:8000

## Step 5: Deploy

### GitHub Pages (Easiest)

1. Create a new GitHub repository
2. Push the `public/` directory
3. Enable GitHub Pages in Settings → Pages
4. Your site is live!

### Netlify

1. Install Netlify CLI: `npm install -g netlify-cli`
2. Deploy: `netlify deploy --dir=public --prod`

### Any Web Host

Upload the `public/` directory contents to your web hosting via FTP/SFTP.

## Updating Your Site

Whenever you publish new posts in WordPress:

1. Run the generator again: `python3 generate.py`
2. Upload/deploy the updated `public/` directory

## Need Help?

- Full documentation: See [README.md](README.md)
- Troubleshooting: Check the README's troubleshooting section
- Issues: Open an issue on GitHub

---

That's it! Your WordPress blog is now a secure, fast static website. 🎉
