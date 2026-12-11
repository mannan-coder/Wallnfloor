import glob
import os
import re

adsense_content = """
    <!-- SEO and AdSense Content Section -->
    <section style="padding: 4rem 1rem; background: var(--bg); border-top: 1px solid var(--border); color: var(--text);">
      <div style="max-width: 1200px; margin: 0 auto; display: grid; grid-template-columns: repeat(auto-fit, minmax(300px, 1fr)); gap: 3rem;">
        
        <div>
          <h2 style="font-family: var(--font-display); font-size: 1.5rem; color: var(--text-strong); margin-bottom: 1rem;">Premium Wallpapers in Rawalpindi & Islamabad</h2>
          <p style="font-size: 0.9rem; line-height: 1.6; color: var(--text-dim); margin-bottom: 1rem;">
            Finding the right wallpapers in Rawalpindi and Islamabad can be a challenging task. At Wall & Floor, we specialize in providing a vast collection of 3D wallpapers, floral designs, and modern geometric patterns specifically curated for the local climate and aesthetic preferences of the twin cities. Whether you are renovating your living room, setting up a new office, or designing a commercial space, our premium wallpapers add a touch of elegance and durability to any wall.
          </p>
          <p style="font-size: 0.9rem; line-height: 1.6; color: var(--text-dim);">
            Our expert installation team in Islamabad ensures a seamless finish without bubbles or peeling. We understand the high humidity levels in certain areas of Rawalpindi, which is why our imported vinyl and non-woven wallpapers are moisture-resistant and highly durable. Upgrade your home interior design with the best wallpapers available in the market.
          </p>
        </div>

        <div>
          <h2 style="font-family: var(--font-display); font-size: 1.5rem; color: var(--text-strong); margin-bottom: 1rem;">Top Flooring Solutions & Interior Decorators</h2>
          <p style="font-size: 0.9rem; line-height: 1.6; color: var(--text-dim); margin-bottom: 1rem;">
            Beyond wallpapers, Wall & Floor stands as one of the leading interior decorators in Islamabad and Rawalpindi, offering top-tier flooring solutions. From SPC waterproof flooring to elegant wooden laminate and vinyl flooring, we provide options that blend aesthetics with extreme durability. Choosing the right flooring is crucial for both residential and commercial spaces, and our experts guide you through the best choices for high-traffic areas.
          </p>
          <p style="font-size: 0.9rem; line-height: 1.6; color: var(--text-dim);">
            Our turnkey interior services mean you don't have to worry about managing multiple contractors. We handle everything from the initial design consultation to the final installation of ceiling panels, wall mouldings, and smart motorized blinds. Transform your entire space with Wall & Floor's comprehensive interior design execution.
          </p>
        </div>

        <div>
          <h2 style="font-family: var(--font-display); font-size: 1.5rem; color: var(--text-strong); margin-bottom: 1rem;">Why Choose Wall & Floor for Your Home Interior?</h2>
          <p style="font-size: 0.9rem; line-height: 1.6; color: var(--text-dim); margin-bottom: 1rem;">
            When searching for "interior design Islamabad" or "wallpapers Rawalpindi", quality and reliability are your top priorities. Wall & Floor has built a reputation for delivering premium home interior design projects on time and within budget. We source our materials globally, ensuring you get access to the latest international trends in wall panels, charcoal sheets, and custom murals right here in Pakistan.
          </p>
          <p style="font-size: 0.9rem; line-height: 1.6; color: var(--text-dim);">
            Ready to upgrade your living or workspace? Our dedicated team is always ready to provide personalized consultations. Contact us today to explore our extensive catalog and discover why we are the preferred choice for premium interior solutions in the twin cities.
          </p>
        </div>

      </div>
    </section>
"""

def main():
    files = ['index.html', 'about-us.html', 'contact-us.html']
    
    for filepath in files:
        if not os.path.exists(filepath):
            continue
            
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # Avoid double injection
        if "Premium Wallpapers in Rawalpindi & Islamabad" in content:
            print(f"Content already injected in {filepath}")
            continue

        # Inject just before </x-dc> or <script data-dc-script
        if '</x-dc>' in content:
            content = content.replace('</x-dc>', adsense_content + '\n</x-dc>')
        elif '<script data-dc-script' in content:
            content = content.replace('<script data-dc-script', adsense_content + '\n<script data-dc-script')
        elif '</body>' in content:
            content = content.replace('</body>', adsense_content + '\n</body>')
            
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
            
        print(f"Injected AdSense content into {filepath}")

if __name__ == '__main__':
    main()
