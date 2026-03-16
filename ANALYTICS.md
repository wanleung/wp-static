# Analytics & Tracking

## Google Analytics

### Quick Setup

Add to [config.json](config.json):

```json
{
  "site": {
    "google_analytics_id": "G-XXXXXXXXXX"
  }
}
```

The Google Analytics 4 tracking code will be automatically added to every page.

### Getting Your Measurement ID

1. **Create GA4 Property:**
   - Go to [analytics.google.com](https://analytics.google.com)
   - Click "Admin" (gear icon)
   - Create a new property or select existing one
   
2. **Get Measurement ID:**
   - Go to Admin → Data Streams
   - Click on your web stream
   - Copy the Measurement ID (format: `G-XXXXXXXXXX`)

3. **Add to Config:**
   ```json
   {
     "site": {
       "google_analytics_id": "G-XXXXXXXXXX"
     }
   }
   ```

4. **Regenerate Site:**
   ```bash
   python3 generate.py
   ```

### Universal Analytics (Legacy)

If you still use UA (being phased out July 2023):

```json
{
  "site": {
    "google_analytics_id": "UA-XXXXXXXXX-X"
  }
}
```

### Testing

**Real-time Verification:**
1. Deploy your site
2. Visit it in a browser
3. Go to Google Analytics → Reports → Realtime
4. You should see your visit appear within seconds

**Check Source Code:**
```bash
curl https://yoursite.com | grep gtag
```

Should show:
```html
<script async src="https://www.googletagmanager.com/gtag/js?id=G-XXXXXXXXXX"></script>
```

## Privacy Considerations

### GDPR / CCPA Compliance

Google Analytics uses cookies and requires consent in many regions.

**Add Cookie Consent Banner:**

You can add this to `templates/base.html`:

```html
<!-- Before closing </body> tag -->
<div id="cookie-consent" style="position:fixed;bottom:0;left:0;right:0;background:#000;color:#fff;padding:1rem;text-align:center;display:none;">
    <p>We use cookies to analyze website traffic. 
    <button onclick="acceptCookies()">Accept</button>
    <button onclick="declineCookies()">Decline</button>
    </p>
</div>

<script>
if (!localStorage.getItem('cookieConsent')) {
    document.getElementById('cookie-consent').style.display = 'block';
}

function acceptCookies() {
    localStorage.setItem('cookieConsent', 'accepted');
    document.getElementById('cookie-consent').style.display = 'none';
    // Load GA here if not already loaded
}

function declineCookies() {
    localStorage.setItem('cookieConsent', 'declined');
    document.getElementById('cookie-consent').style.display = 'none';
    // Disable GA
    window['ga-disable-G-XXXXXXXXXX'] = true;
}
</script>
```

**Or use a library:**
- [Cookie Consent](https://github.com/osano/cookieconsent)
- [GDPR Cookie Consent](https://wordpress.org/plugins/gdpr-cookie-consent/)

### IP Anonymization

Google Analytics 4 anonymizes IP addresses by default. For Universal Analytics, you needed to enable it manually.

## Privacy-Focused Alternatives

### Plausible Analytics

**Pros:**
- No cookies needed
- GDPR compliant by default
- Lightweight (< 1 KB script)
- Simple, beautiful dashboard

**Setup:**

1. Sign up at [plausible.io](https://plausible.io)
2. Add tracking code to `templates/base.html`:

```html
<!-- In <head> section -->
<script defer data-domain="yourdomain.com" src="https://plausible.io/js/script.js"></script>
```

### Fathom Analytics

**Pros:**
- Privacy-first
- No cookie banner needed
- Fast and lightweight
- EU isolation available

**Setup:**

1. Sign up at [usefathom.com](https://usefathom.com)
2. Add tracking code to `templates/base.html`:

```html
<!-- Before closing </head> -->
<script src="https://cdn.usefathom.com/script.js" data-site="ABCDEFGH" defer></script>
```

### Umami (Self-Hosted)

**Pros:**
- Open source
- Self-hosted (full control)
- No cookies
- Simple and fast

**Setup:**

1. Deploy Umami on your server: [umami.is/docs](https://umami.is/docs)
2. Create a website in Umami dashboard
3. Add tracking code to `templates/base.html`:

```html
<script async defer data-website-id="your-website-id" src="https://your-umami-instance.com/umami.js"></script>
```

### Matomo (Self-Hosted)

**Pros:**
- Open source
- Self-hosted
- Full data ownership
- Feature-rich

**Setup:**

1. Install Matomo: [matomo.org/docs/installation](https://matomo.org/docs/installation/)
2. Add tracking code from Matomo dashboard to `templates/base.html`

## Custom Analytics Integration

### Manual Integration

For other analytics services, add their tracking code to `templates/base.html`:

```html
<!-- In <head> section -->
{% if site.custom_analytics_code %}
{{ site.custom_analytics_code|safe }}
{% endif %}
```

Then in `config.json`:

```json
{
  "custom_analytics_code": "<script>/* Your custom tracking code */</script>"
}
```

### For Specific Services

**Cloudflare Web Analytics:**
```html
<!-- Before closing </body> -->
<script defer src='https://static.cloudflareinsights.com/beacon.min.js' data-cf-beacon='{"token": "your-token"}'></script>
```

**Microsoft Clarity:**
```html
<script type="text/javascript">
(function(c,l,a,r,i,t,y){
    c[a]=c[a]||function(){(c[a].q=c[a].q||[]).push(arguments)};
    t=l.createElement(r);t.async=1;t.src="https://www.clarity.ms/tag/"+i;
    y=l.getElementsByTagName(r)[0];y.parentNode.insertBefore(t,y);
})(window, document, "clarity", "script", "YOUR_PROJECT_ID");
</script>
```

**Hotjar:**
```html
<script>
(function(h,o,t,j,a,r){
    h.hj=h.hj||function(){(h.hj.q=h.hj.q||[]).push(arguments)};
    h._hjSettings={hjid:YOUR_HOTJAR_ID,hjsv:6};
    a=o.getElementsByTagName('head')[0];
    r=o.createElement('script');r.async=1;
    r.src=t+h._hjSettings.hjid+j+h._hjSettings.hjsv;
    a.appendChild(r);
})(window,document,'https://static.hotjar.com/c/hotjar-','.js?sv=');
</script>
```

## Adding Multiple Analytics Services

Edit `templates/base.html` to include multiple services:

```html
<head>
    <!-- ... existing head content ... -->
    
    {% if site.google_analytics_id %}
    <!-- Google Analytics -->
    <script async src="https://www.googletagmanager.com/gtag/js?id={{ site.google_analytics_id }}"></script>
    <script>
        window.dataLayer = window.dataLayer || [];
        function gtag(){dataLayer.push(arguments);}
        gtag('js', new Date());
        gtag('config', '{{ site.google_analytics_id }}');
    </script>
    {% endif %}
    
    {% if site.plausible_domain %}
    <!-- Plausible Analytics -->
    <script defer data-domain="{{ site.plausible_domain }}" src="https://plausible.io/js/script.js"></script>
    {% endif %}
    
    {% if site.fathom_site_id %}
    <!-- Fathom Analytics -->
    <script src="https://cdn.usefathom.com/script.js" data-site="{{ site.fathom_site_id }}" defer></script>
    {% endif %}
</head>
```

Then in `config.json`:

```json
{
  "site": {
    "google_analytics_id": "G-XXXXXXXXXX",
    "plausible_domain": "yourdomain.com",
    "fathom_site_id": "ABCDEFGH"
  }
}
```

## Event Tracking

### Google Analytics Events

Add custom event tracking in your templates or JavaScript:

```html
<!-- In templates/base.html, before </body> -->
<script>
// Track external link clicks
document.addEventListener('DOMContentLoaded', function() {
    document.querySelectorAll('a[href^="http"]').forEach(function(link) {
        if (!link.href.includes(location.hostname)) {
            link.addEventListener('click', function(e) {
                gtag('event', 'click', {
                    'event_category': 'outbound',
                    'event_label': link.href
                });
            });
        }
    });
    
    // Track email link clicks
    document.querySelectorAll('a[href^="mailto:"]').forEach(function(link) {
        link.addEventListener('click', function() {
            gtag('event', 'click', {
                'event_category': 'contact',
                'event_label': 'email'
            });
        });
    });
});
</script>
```

## Performance Impact

| Service | Script Size | Performance Impact |
|---------|-------------|-------------------|
| Google Analytics 4 | ~45 KB | Medium |
| Universal Analytics | ~17 KB | Low |
| Plausible | < 1 KB | Minimal |
| Fathom | ~1 KB | Minimal |
| Cloudflare | ~5 KB | Very Low |
| Matomo (self-hosted) | ~20 KB | Low-Medium |

**Best Practices:**
- Load analytics scripts asynchronously (`async` or `defer`)
- Consider using `defer` to not block page rendering
- Use only what you need - don't load multiple heavy trackers

## Debugging

### Chrome DevTools

1. Open DevTools (F12)
2. Go to Network tab
3. Filter by "gtag" or "analytics"
4. Reload page
5. Check if tracking scripts load successfully

### Google Tag Assistant

Install [Google Tag Assistant](https://tagassistant.google.com/) Chrome extension to verify GA setup.

### Console Testing

```javascript
// Check if GA is loaded
console.log(typeof gtag);  // Should show "function"

// Send test event
gtag('event', 'test_event', {
    'event_category': 'testing',
    'event_label': 'manual_test'
});
```

## Summary

✅ **Google Analytics is now supported:**
- Add `google_analytics_id` to config.json
- Tracking code added automatically to all pages
- Works with GA4 and Universal Analytics

✅ **Privacy-focused alternatives available**

✅ **Easy to add custom tracking services**

---

**Related:** [README.md](README.md) | [FAQ.md](FAQ.md) | [QUICKSTART.md](QUICKSTART.md)
