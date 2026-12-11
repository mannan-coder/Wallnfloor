import glob
import re

def update_adsense_compliance():
    html_files = glob.glob("*.html")
    print(f"Found {len(html_files)} HTML files for AdSense compliance update.")
    
    adsense_tag = '<script async src="https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-8770030989673919" crossorigin="anonymous"></script>'
    
    count = 0
    for filepath in html_files:
        with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()
            
        original_content = content
        
        # 1. Ensure AdSense script tag is present in <head>
        if 'ca-pub-8770030989673919' not in content:
            if '<head>' in content:
                content = content.replace('<head>', '<head>\n' + adsense_tag, 1)
                
        if content != original_content:
            with open(filepath, "w", encoding="utf-8") as f:
                f.write(content)
            count += 1
            
    print(f"Successfully added AdSense script tag to {count} HTML files!")

def update_privacy_policy_adsense_clause():
    filepath = "privacy-policy.html"
    with open(filepath, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()
        
    adsense_privacy_section = '''
    <!-- Google AdSense & Cookies Privacy Disclosure -->
    <div style="margin-block: 2rem; padding: 1.5rem; background: rgba(255,255,255,0.03); border-left: 4px solid var(--accent-gold); border-radius: 4px;">
      <h3 style="color: var(--text-strong); font-size: 1.2rem; margin-bottom: 0.8rem;">Google AdSense & Third-Party Advertising Cookies</h3>
      <p style="color: var(--text-dim); line-height: 1.6; margin-bottom: 0.8rem;">
        Wall & Floor Home Interior uses Google AdSense to serve advertisements on our website. Google and other third-party vendors use cookies (such as the DART cookie) to serve ads based on a user's prior visits to our website or other websites on the Internet.
      </p>
      <ul style="color: var(--text-dim); line-height: 1.6; padding-left: 1.2rem; margin-bottom: 0.8rem;">
        <li>Third-party vendors, including Google, use cookies to serve ads based on user's previous visits to our website or other websites.</li>
        <li>Google's use of advertising cookies enables it and its partners to serve ads to users based on their visit to our sites and/or other sites on the Internet.</li>
        <li>Users may opt out of personalized advertising by visiting <a href="https://www.google.com/settings/ads" target="_blank" rel="noopener" style="color: var(--accent-gold); text-decoration: underline;">Google Ads Settings</a>. Alternatively, users can opt out of a third-party vendor's use of cookies for personalized advertising by visiting <a href="https://www.aboutads.info" target="_blank" rel="noopener" style="color: var(--accent-gold); text-decoration: underline;">www.aboutads.info</a>.</li>
      </ul>
      <p style="color: var(--text-dim); line-height: 1.6;">
        For more information on how Google collects and processes data when you use our site, please visit <a href="https://policies.google.com/technologies/partner-sites" target="_blank" rel="noopener" style="color: var(--accent-gold); text-decoration: underline;">How Google uses information from sites or apps that use our services</a>.
      </p>
    </div>
    '''
    
    if "Google AdSense & Third-Party Advertising Cookies" not in content:
        # Append before footer or near content end
        if '</main>' in content:
            content = content.replace('</main>', adsense_privacy_section + '\n</main>', 1)
        elif '</article>' in content:
            content = content.replace('</article>', adsense_privacy_section + '\n</article>', 1)
        elif '<footer>' in content:
            content = content.replace('<footer>', adsense_privacy_section + '\n<footer>', 1)
            
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(content)
        print("Successfully updated Privacy Policy with mandatory Google AdSense Cookie disclosures!")

if __name__ == "__main__":
    update_adsense_compliance()
    update_privacy_policy_adsense_clause()
