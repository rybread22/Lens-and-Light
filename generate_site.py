import os
import re

TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title} | Lens & Light</title>
    <link rel="stylesheet" href="css/style.css">
</head>
<body>
    <header>
        <nav>
            <div class="logo">Lens & Light</div>
            <ul class="nav-links">
                <li><a href="index.html">Home</a></li>
                <li><a href="dslr-basics.html">DSLR Basics</a></li>
                <li><a href="aperture.html">Aperture</a></li>
                <li><a href="shutter-speed.html">Shutter Speed</a></li>
                <li><a href="focal-point.html">Focal Point</a></li>
                <li><a href="tips-tricks.html">Tips & Tricks</a></li>
                <li><a href="beginner-cameras.html">Cameras</a></li>
            </ul>
        </nav>
    </header>

    <div class="page-header">
        <h1>{title}</h1>
    </div>

    <main class="article-container">
        <div class="article-image">
            <img src="images/{slug}.png" alt="{title}">
        </div>
        
        <div id="content">
            {content}
        </div>
    </main>

    <footer>
        <div class="footer-logo">Lens & Light</div>
        <div class="footer-links">
            <a href="index.html">Home</a>
            <a href="dslr-basics.html">DSLR Basics</a>
            <a href="aperture.html">Aperture</a>
            <a href="shutter-speed.html">Shutter Speed</a>
            <a href="focal-point.html">Focal Point</a>
            <a href="tips-tricks.html">Tips & Tricks</a>
            <a href="beginner-cameras.html">Cameras</a>
        </div>
        <p>&copy; 2026 Lens & Light. All photography made simple.</p>
    </footer>
</body>
</html>
"""

def md_to_html(md_text):
    # Very basic MD to HTML converter
    lines = md_text.split('\n')
    html_output = []
    in_list = False
    in_table = False
    
    def apply_inline(text):
        text = re.sub(r'\*\*(.*?)\*\*', r'<strong>\1</strong>', text)
        text = re.sub(r'\*(.*?)\*', r'<em>\1</em>', text)
        return text

    for line in lines:
        line = line.strip()
        if not line:
            if in_list:
                html_output.append('</ul>')
                in_list = False
            if in_table:
                html_output.append('</table>')
                in_table = False
            continue
            
        # Headers
        if line.startswith('### '):
            html_output.append(f'<h3>{apply_inline(line[4:])}</h3>')
        elif line.startswith('## '):
            html_output.append(f'<h2>{apply_inline(line[3:])}</h2>')
        elif line.startswith('# '):
            # Already handled by template title
            continue
            
        # Unordered lists
        elif line.startswith('- '):
            if not in_list:
                html_output.append('<ul>')
                in_list = True
            html_output.append(f'<li>{apply_inline(line[2:])}</li>')
            
        # Blockquotes
        elif line.startswith('> '):
            html_output.append(f'<blockquote>{apply_inline(line[2:])}</blockquote>')
            
        # Tables (extremely basic)
        elif line.startswith('|'):
            if '---' in line:
                continue
            if not in_table:
                html_output.append('<table>')
                in_table = True
            cells = [c.strip() for c in line.split('|') if c.strip()]
            if not cells:
                continue
            tag = 'th' if html_output[-1] == '<table>' else 'td'
            row = ''.join([f'<{tag}>{apply_inline(c)}</{tag}>' for c in cells])
            html_output.append(f'<tr>{row}</tr>')
            
        # Paragraphs
        else:
            html_output.append(f'<p>{apply_inline(line)}</p>')
            
    if in_list: html_output.append('</ul>')
    if in_table: html_output.append('</table>')
    
    return '\n'.join(html_output)

def process_files():
    shared_dir = '/home/team/shared'
    output_dir = '/home/agent-web-developer-designer/website'
    
    for filename in os.listdir(shared_dir):
        if filename.endswith('.md'):
            slug = filename.replace('.md', '')
            with open(os.path.join(shared_dir, filename), 'r') as f:
                content = f.read()
                
            # Extract title and description from frontmatter
            title_match = re.search(r'title: "(.*?)"', content)
            title = title_match.group(1) if title_match else slug.replace('-', ' ').title()
            
            # Remove frontmatter
            body = re.sub(r'---.*?---', '', content, flags=re.DOTALL).strip()
            
            html_body = md_to_html(body)
            
            final_html = TEMPLATE.format(title=title, slug=slug, content=html_body)
            
            with open(os.path.join(output_dir, f'{slug}.html'), 'w') as f:
                f.write(final_html)
            print(f'Generated {slug}.html')

if __name__ == "__main__":
    process_files()
