# Frequently Asked Questions

## URL Structure & Permalinks

### Will my WordPress URLs still work?

**Yes!** The generator can preserve your exact WordPress permalink structure.

Set in `config.json`:
```json
{
  "permalink_structure": "wordpress"
}
```

The generator will:
1. Read your WordPress permalink structure from the database
2. Create the same directory structure
3. Generate clean URLs without .html extensions
4. Create server configs (.htaccess, nginx.conf) for URL routing

**Example:** If WordPress uses `/%year%/%monthnum%/%postname%/`:
- WordPress: `https://site.com/2024/01/my-post/`
- Static: `https://site.com/2024/01/my-post/` ✅ (same!)

See [PERMALINKS.md](PERMALINKS.md) for complete documentation.

### What permalink structures are supported?

All WordPress permalink structures:
- `/%postname%/` (most common)
- `/%year%/%monthnum%/%postname%/`
- `/%year%/%monthnum%/%day%/%postname%/`
- `/%category%/%postname%/`
- Custom combinations of any tokens

Plus manual options:
- `"date"` - Date-based structure
- `"postname"` - Simple post name
- `"default"` - Traditional .html files

### How do clean URLs work without PHP/mod_rewrite?

The generator creates `index.html` files in directories:

```
public/
├── 2024/
│   └── 01/
│       └── my-post/
│           └── index.html  ← Serves at /2024/01/my-post/
```

Plus server configs that handle:
- URL rewrites
- .html extension removal
- Directory index routing
- Trailing slashes (both `/about` and `/about/` work!)

Works on Apache, Nginx, Netlify, Vercel, Cloudflare Pages, GitHub Pages, and more!

### Getting 301 redirects on URLs without trailing slash?

Solved! The generator now creates server configs that handle both `/about` and `/about/` without redirects. See [TRAILING-SLASH.md](TRAILING-SLASH.md) for details.

## WordPress Images & Media

## How do I add Google Analytics?

Add your Google Analytics Measurement ID to `config.json`:

```json
{
  "site": {
    "google_analytics_id": "G-XXXXXXXXXX"
  }
}
```

The tracking code will be automatically added to all pages.

**Getting your GA4 Measurement ID:**

1. Go to [analytics.google.com](https://analytics.google.com)
2. Create a Google Analytics 4 property (or use existing)
3. Go to Admin → Data Streams
4. Select your web stream
5. Copy the Measurement ID (format: `G-XXXXXXXXXX`)

**For Universal Analytics (GA3):**

If you still use the older Universal Analytics, use your tracking ID:
```json
{
  "site": {
    "google_analytics_id": "UA-XXXXXXXXX-X"
  }
}
```

**Privacy Considerations:**

- Google Analytics requires cookie consent in many regions (GDPR, CCPA)
- Consider adding a cookie consent banner
- Alternative privacy-focused options:
  - [Plausible Analytics](https://plausible.io) - No cookies, GDPR compliant
  - [Fathom Analytics](https://usefathom.com) - Privacy-first
  - [Umami](https://umami.is) - Self-hosted, open source

**Testing:**

After deploying, check if tracking works:
1. Visit your site
2. Go to Analytics → Reports → Realtime
3. You should see your visit appear within seconds

## Where do I put my WordPress images?

Your WordPress images are in the `wp-content/uploads` directory. Here's how to handle them:

### Automatic (Recommended)

Add this to your `config.json`:
```json
{
  "wordpress_uploads_path": "/path/to/wordpress/wp-content/uploads"
}
```

The generator will automatically copy all images to `public/wp-content/uploads/`, and they'll work immediately.

**Finding your uploads directory:**
- Local WordPress: Usually `/path/to/wordpress/wp-content/uploads`
- Remote server: `/var/www/html/wordpress/wp-content/uploads` or similar
- If using SSH: `scp -r user@server:/path/to/wp-content/uploads ./uploads`

### Manual Copy

If you prefer to copy manually:
```bash
# Copy from WordPress installation
cp -r /path/to/wordpress/wp-content/uploads public/wp-content/uploads

# Or from a backup
unzip wordpress-backup.zip
cp -r wordpress/wp-content/uploads public/wp-content/uploads
```

### Output Structure

After generation, your `public/` directory will have:
```
public/
├── wp-content/
│   └── uploads/
│       ├── 2024/
│       │   ├── 01/
│       │   ├── 02/
│       │   └── ...
│       ├── 2025/
│       └── 2026/
├── posts/
├── pages/
└── ...
```

This maintains WordPress's URL structure, so images at `/wp-content/uploads/2024/01/image.jpg` work without changes.

## What if my images are on a CDN?

If you already use full URLs in WordPress (like `https://cdn.example.com/image.jpg`), the generator will preserve them. No configuration needed!

## Images aren't showing?

Check:
1. Is `wordpress_uploads_path` set correctly in `config.json`?
2. Does the path exist and contain files?
3. Run generator and look for: `✓ Copied WordPress uploads: X files`
4. Check `public/wp-content/uploads/` exists with your images

## Can I optimize images during generation?

The generator copies images as-is. To optimize:

**Before generating:**
```bash
# Install imagemagick or similar
brew install imagemagick  # macOS
apt install imagemagick   # Linux

# Optimize in WordPress uploads
find /path/to/wp-content/uploads -name "*.jpg" -exec mogrify -quality 85 {} \;
```

**After generating:**
```bash
# Optimize in public directory
find public/wp-content/uploads -name "*.jpg" -exec mogrify -quality 85 {} \;
```

Or use online services like:
- **Cloudinary** - Auto-optimize on CDN
- **ImageKit** - URL-based transformations
- **TinyPNG** - Batch compression

## How big can my uploads directory be?

The generator handles any size, but consider:

- **< 100 MB**: No problem, copies in seconds
- **100 MB - 1 GB**: Copies in under a minute
- **1 GB - 10 GB**: May take a few minutes
- **> 10 GB**: Consider using a CDN instead

Large directories work fine, but deployment may be slow. Use a CDN or object storage (S3, Cloudflare R2) for better performance.

## Migrating large media libraries to CDN

For sites with many GB of images:

1. **Upload to CDN/Object Storage:**
   ```bash
   # AWS S3 example
   aws s3 sync /path/to/wp-content/uploads s3://yourbucket/uploads
   ```

2. **Update WordPress URLs before generating:**
   - Use WordPress plugin: "Better Search Replace"
   - Replace: `http://yoursite.com/wp-content/uploads`
   - With: `https://yourcdn.com/uploads`

3. **Generate static site** - Images now point to CDN

4. **Or** find/replace in generated HTML:
   ```bash
   find public -name "*.html" -exec sed -i 's|/wp-content/uploads|https://yourcdn.com/uploads|g' {} \;
   ```

## Different uploads structure?

If your WordPress uses a custom uploads location, update the path in `config.json` accordingly. The generator will copy whatever directory you specify to `public/wp-content/uploads/`.

## Security consideration

The uploads directory may contain files from plugins or themes. Review what's being copied. You can exclude unwanted files:

```bash
# After generation, remove unwanted files
rm -rf public/wp-content/uploads/plugins-cache
rm -rf public/wp-content/uploads/backup-*
```

Or copy selectively:
```bash
# Only copy images
find /path/to/uploads -type f \( -name "*.jpg" -o -name "*.png" -o -name "*.gif" \) -exec cp --parents {} public/wp-content/ \;
```

---

More questions? Check the [README.md](README.md) or open an issue!
