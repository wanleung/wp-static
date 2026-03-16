# URL Structure & Permalinks

## Preserving WordPress URLs

The generator can preserve your WordPress permalink structure, ensuring all existing links continue to work!

## Permalink Structure Options

Configure in `config.json`:

```json
{
  "permalink_structure": "wordpress"
}
```

### Available Options:

#### 1. `"wordpress"` (Recommended)
Automatically detects and uses your WordPress permalink structure from the database.

**Supported WordPress structures:**
- `/%postname%/` → `/my-post-title/`
- `/%year%/%monthnum%/%postname%/` → `/2024/01/my-post-title/`
- `/%year%/%monthnum%/%day%/%postname%/` → `/2024/01/15/my-post-title/`
- `/%category%/%postname%/` → `/tech/my-post-title/`
- Any custom combination of tokens

**WordPress Tokens Supported:**
- `%year%` - Four digit year
- `%monthnum%` - Two digit month
- `%day%` - Two digit day
- `%hour%`, `%minute%`, `%second%` - Time components
- `%postname%` - Post slug
- `%post_id%` - Post ID number
- `%category%` - First category
- `%author%` - Post author

#### 2. `"date"`
Date-based structure: `/2024/01/15/post-slug/`

```json
{
  "permalink_structure": "date"
}
```

#### 3. `"postname"`
Simple post name only: `/post-slug/`

```json
{
  "permalink_structure": "postname"
}
```

#### 4. `"default"`
Traditional structure with .html extension: `/posts/post-slug.html`

```json
{
  "permalink_structure": "default"
}
```

## How It Works

### Clean URLs (No .html Extension)

When using `wordpress`, `date`, or `postname` structures:

1. **Files are created as `index.html` in directories:**
   ```
   public/
   ├── 2024/
   │   └── 01/
   │       └── my-post/
   │           └── index.html
   ```

2. **URLs work without extensions:**
   - ✅ `https://yourblog.com/2024/01/my-post/`
   - ✅ `https://yourblog.com/2024/01/my-post`
   
3. **Server configs handle routing automatically**

### Server Configuration Files

The generator automatically creates configuration files for all major hosting platforms:

#### Apache (`.htaccess`)
- Clean URL rewrites
- .html extension removal
- Security headers
- Compression
- Browser caching

#### Nginx (`nginx.conf`)
- try_files directives
- Clean URL handling
- Security headers
- Gzip compression
- Cache control

#### Netlify (`_redirects`, `netlify.toml`)
- URL rewrites
- Clean URLs
- Security headers
- Deploy config

## Example Setups

### WordPress Uses: `/%year%/%monthnum%/%day%/%postname%/`

**Config:**
```json
{
  "permalink_structure": "wordpress"
}
```

**Generated Structure:**
```
public/
├── 2024/
│   ├── 01/
│   │   ├── 15/
│   │   │   └── my-first-post/
│   │   │       └── index.html
│   │   └── 16/
│   │       └── another-post/
│   │           └── index.html
├── about/
│   └── index.html             ← Pages also get clean URLs
├── contact/
│   └── index.html
```

**URLs:**
- Posts: `https://yourblog.com/2024/01/15/my-first-post/`
- Pages: `https://yourblog.com/about/`

### WordPress Uses: `/%postname%/`

**Config:**
```json
{
  "permalink_structure": "wordpress"
}
```

**Generated Structure:**
```
public/
├── my-first-post/
│   └── index.html
├── another-post/
│   └── index.html
├── about/
│   └── index.html             ← Pages
├── contact/
│   └── index.html
```

**URLs:**
- Posts: `https://yourblog.com/my-first-post/`
- Pages: `https://yourblog.com/about/`

### Simple .HTML Files

**Config:**
```json
{
  "permalink_structure": "default"
}
```

**Generated Structure:**
```
├── pages/
│   ├── about.html
│   └── contact.html
```

**URLs:**
- Posts: `https://yourblog.com/posts/my-first-post.html`
- Pages: `https://yourblog.com/pages/about.html`

## Deployment Instructions

### Trailing Slashes

**Important:** The generator handles both `/about` and `/about/` without 301 redirects. See [TRAILING-SLASH.md](TRAILING-SLASH.md) for details.

### Apache (Shared Hosting, cPanel)

1. Upload everything including `.htaccess`
2. The .htaccess file is generated automatically
3. Clean URLs work immediately!

### Nginx

1. Add the generated `nginx.conf` snippet to your server block
2. Reload nginx: `sudo nginx -s reload`

Example:
```nginx
server {
    listen 80;
    server_name yourblog.com;
    root /var/www/yourblog/public;
    
    # Include generated config
    include /var/www/yourblog/public/nginx.conf;
}
```

### Netlify

1. Deploy the `public/` directory
2. Netlify automatically uses `_redirects` and `netlify.toml`
3. Clean URLs work automatically!

Deploy:
```bash
netlify deploy --dir=public --prod
```

### GitHub Pages

GitHub Pages automatically serves `index.html` files in directories:
```bash
# Push to GitHub
git add public/
git commit -m "Deploy static blog"
git push origin main

# Enable GitHub Pages in repository settings
```

### Vercel

Create `vercel.json` in the output directory:
```json
{
  "cleanUrls": true,
  "trailingSlash": false
}
```

Deploy:
```bash
vercel --prod
```

### AWS S3 + CloudFront

1. Upload to S3
2. Configure CloudFront with Lambda@Edge for clean URLs
3. Or use S3 website hosting with index document: `index.html`

### Cloudflare Pages

1. Deploy the `public/` directory
2. Add to Build settings:
   - Build command: `python generate.py`
   - Build output directory: `public`
3. Clean URLs work automatically!

## Testing Locally

### Python HTTP Server (Built-in)

```bash
cd public
python3 -m http.server 8000
```
📝 Note: Basic Python server may not handle clean URLs perfectly. Use for content preview only.

### With Clean URL Support

**Using PHP:**
```bash
cd public
php -S localhost:8000
```

**Using Node.js (http-server):**
```bash
npm install -g http-server
cd public
http-server -p 8000
```

**Using Caddy:**
```bash
cd public
caddy file-server --listen :8000
```

## Troubleshooting

### 404 Errors on Clean URLs

**Apache:** Ensure `.htaccess` is uploaded and `mod_rewrite` is enabled
```bash
# Check if mod_rewrite is enabled
apache2ctl -M | grep rewrite
```

**Nginx:** Make sure you added the nginx.conf snippet to your server block

**Netlify:** Check that `_redirects` and `netlify.toml` are in the root

### Links in Content Point to Old URLs

WordPress content may contain hardcoded links. Search and replace:

```bash
# Find all .html files with old domain
grep -r "oldsite.com" public/

# Replace (be careful!)
find public -name "*.html" -exec sed -i 's|http://oldsite.com|https://newsite.com|g' {} \;
```

Or use WordPress plugins before generating:
- **Better Search Replace** - Find and replace in database
- **Velvet Blues Update URLs** - Update URLs in content

### Case Sensitivity

Linux/Unix filesystems are case-sensitive. Ensure:
- WordPress slugs match generated files
- Links use consistent casing

## SEO Considerations

### Redirects from Old URLs

If changing domains or URL structure, set up 301 redirects:

**Apache (.htaccess):**
```apache
# Redirect old site to new
Redirect 301 / https://newsite.com/

# Specific redirects
Redirect 301 /old-post.html /2024/01/new-post/
```

**Nginx:**
```nginx
# Redirect old domain
server {
    server_name oldsite.com;
    return 301 https://newsite.com$request_uri;
}

# Specific redirects
rewrite ^/old-post.html$ /2024/01/new-post/ permanent;
```

### Update Search Engines

1. **Google Search Console:**
   - Submit new sitemap.xml
   - Request re-indexing
   
2. **Bing Webmaster Tools:**
   - Submit sitemap
   
3. **Social Media:**
   - Update Facebook debugger
   - Update Twitter cards

### Canonical URLs

The generator uses clean URLs in all internal links, RSS feeds, and sitemaps automatically.

## Performance Benefits

### Clean URLs vs .html Extensions

**Clean URLs:** `/my-post/`
- More memorable
- Better for SEO
- Professional appearance
- Consistent with WordPress

**.html URLs:** `/posts/my-post.html`
- Simpler server config
- Works everywhere
- Explicit file type

Both work great! Choose based on your preference and hosting capabilities.

---

Need help? Check [FAQ.md](FAQ.md) or [README.md](README.md)
