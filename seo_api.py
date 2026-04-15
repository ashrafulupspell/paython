from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse
import re

app = Flask(__name__)
CORS(app)

def analyze_seo(url):
    """Analyze a webpage for on-page SEO issues"""
    
    result = {
        'critical': [],
        'warnings': [],
        'good': [],
        'score': 100
    }
    
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Title Tag Check
        title = soup.find('title')
        if not title or not title.string or not title.string.strip():
            result['critical'].append("❌ Missing or empty title tag - This is critical for SEO!")
            result['score'] -= 15
        else:
            title_text = title.string.strip()
            title_len = len(title_text)
            if title_len < 30:
                result['warnings'].append(f"⚠️ Title tag is too short ({title_len} characters). Aim for 50-60 characters.")
                result['score'] -= 5
            elif title_len > 60:
                result['warnings'].append(f"⚠️ Title tag is too long ({title_len} characters). Google cuts off after 60 characters.")
                result['score'] -= 5
            else:
                result['good'].append(f"✅ Title tag length is optimal ({title_len} characters)")
        
        # Meta Description Check
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        if not meta_desc or not meta_desc.get('content') or not meta_desc['content'].strip():
            result['critical'].append("❌ Missing meta description - This hurts click-through rates from search results!")
            result['score'] -= 15
        else:
            desc_text = meta_desc['content'].strip()
            desc_len = len(desc_text)
            if desc_len < 120:
                result['warnings'].append(f"⚠️ Meta description is too short ({desc_len} characters). Aim for 150-160 characters.")
                result['score'] -= 5
            elif desc_len > 160:
                result['warnings'].append(f"⚠️ Meta description is too long ({desc_len} characters). Google cuts off after 160 characters.")
                result['score'] -= 5
            else:
                result['good'].append(f"✅ Meta description length is good ({desc_len} characters)")
        
        # H1 Heading Check
        h1_tags = soup.find_all('h1')
        if len(h1_tags) == 0:
            result['critical'].append("❌ No H1 heading found - Each page must have exactly one H1 tag!")
            result['score'] -= 15
        elif len(h1_tags) > 1:
            result['warnings'].append(f"⚠️ Multiple H1 tags found ({len(h1_tags)}). Use only one H1 per page.")
            result['score'] -= 10
        else:
            h1_text = h1_tags[0].get_text().strip()
            if len(h1_text) == 0:
                result['critical'].append("❌ H1 tag exists but is empty!")
                result['score'] -= 10
            else:
                result['good'].append(f"✅ H1 heading present")
        
        # H2 Headings Check
        h2_tags = soup.find_all('h2')
        if len(h2_tags) == 0:
            result['warnings'].append("⚠️ No H2 headings found. Use H2 tags to structure your content.")
            result['score'] -= 5
        else:
            result['good'].append(f"✅ Found {len(h2_tags)} H2 headings")
        
        # Images Alt Text Check
        images = soup.find_all('img')
        images_without_alt = [img for img in images if not img.get('alt')]
        
        if len(images) == 0:
            result['warnings'].append("⚠️ No images found on the page.")
        elif len(images_without_alt) > 0:
            result['critical'].append(f"❌ {len(images_without_alt)} out of {len(images)} images missing alt text")
            result['score'] -= min(len(images_without_alt), 15)
        else:
            result['good'].append(f"✅ All {len(images)} images have alt text")
        
        # HTTPS Check
        parsed_url = urlparse(url)
        if parsed_url.scheme != 'https':
            result['critical'].append("❌ Website is not using HTTPS - Google ranks HTTPS sites higher!")
            result['score'] -= 10
        else:
            result['good'].append("✅ Using HTTPS - Secure connection!")
        
        # Viewport Check
        viewport = soup.find('meta', attrs={'name': 'viewport'})
        if not viewport:
            result['warnings'].append("⚠️ Missing viewport meta tag - Page may not be mobile-friendly!")
            result['score'] -= 5
        else:
            result['good'].append("✅ Viewport meta tag found - Mobile friendly")
        
        # Content Length Check
        text_content = soup.get_text()
        word_count = len(re.findall(r'\b\w+\b', text_content))
        
        if word_count < 300:
            result['warnings'].append(f"⚠️ Low word count ({word_count} words). Aim for 300+ words.")
            result['score'] -= 5
        else:
            result['good'].append(f"✅ Good content length (~{word_count} words)")
        
        # Ensure score doesn't go below 0
        result['score'] = max(0, result['score'])
        
    except Exception as e:
        result['critical'].append(f"❌ Error: {str(e)}")
        result['score'] = 0
    
    return result

@app.route('/analyze', methods=['POST'])
def analyze():
    try:
        data = request.json
        url = data.get('url')
        
        if not url:
            return jsonify({'error': 'URL is required'}), 400
        
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        results = analyze_seo(url)
        results['url'] = url
        
        return jsonify(results)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'healthy'})

if __name__ == '__main__':
    print("\n" + "="*50)
    print("🚀 SEO Analyzer API Server")
    print("="*50)
    print("\n✅ Server is running on http://localhost:5000")
    print("📡 Open index.html in your browser to use the tool")
    print("\n⚠️  Press Ctrl+C to stop the server\n")
    print("="*50 + "\n")
    app.run(debug=True, port=5000, host='0.0.0.0')