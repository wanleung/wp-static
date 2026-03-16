#!/bin/bash
# Example deployment script for static blog

echo "🚀 Deploying Static Blog"
echo "======================="
echo ""

# Generate fresh static site
echo "📦 Generating site..."
python3 generate.py

if [ $? -ne 0 ]; then
    echo "❌ Generation failed!"
    exit 1
fi

echo ""
echo "✅ Site generated successfully!"
echo ""

# Deployment options
echo "Choose deployment method:"
echo "1) Netlify"
echo "2) GitHub Pages"
echo "3) AWS S3"
echo "4) FTP/SFTP"
echo "5) Local preview only"
echo ""
read -p "Enter option (1-5): " option

case $option in
    1)
        echo ""
        echo "Deploying to Netlify..."
        if command -v netlify &> /dev/null; then
            cd public && netlify deploy --prod
        else
            echo "⚠️  Netlify CLI not installed. Install with: npm install -g netlify-cli"
        fi
        ;;
    2)
        echo ""
        echo "Pushing to GitHub..."
        git add public/
        git commit -m "Deploy: $(date '+%Y-%m-%d %H:%M:%S')"
        git push origin main
        echo "✅ Pushed to GitHub. Enable GitHub Pages in repository settings."
        ;;
    3)
        echo ""
        read -p "Enter S3 bucket name: " bucket
        echo "Syncing to S3..."
        aws s3 sync public/ s3://$bucket/ --delete
        echo "✅ Deployed to S3"
        ;;
    4)
        echo ""
        echo "📁 Upload the 'public/' directory contents to your web server"
        echo "   via FTP, SFTP, or your hosting control panel."
        ;;
    5)
        echo ""
        echo "Starting local preview..."
        cd public
        python3 -m http.server 8000 &
        SERVER_PID=$!
        echo ""
        echo "✅ Server running at http://localhost:8000"
        echo "   Press Ctrl+C to stop"
        wait $SERVER_PID
        ;;
    *)
        echo "Invalid option"
        ;;
esac

echo ""
echo "✅ Done!"
