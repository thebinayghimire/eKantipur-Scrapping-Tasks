import json
from playwright.sync_api import sync_playwright

def scrape():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        # ── Task 1: Entertainment News ──────────────────────────
        print("Going to entertainment page...")
        page.goto("https://ekantipur.com/entertainment")
        page.wait_for_load_state("networkidle")
        page.wait_for_selector(".category-description")

        entertainment_news = []
        cards = page.query_selector_all(".category-description")
        print(f"Found {len(cards)} articles")

        for card in cards[:5]:
            # Title - from h2 > a (confirmed in your screenshot)
            title_el = card.query_selector("h2 a")

            # Image
            img_el = card.query_selector("img")

            # Author - from .author-name p a (confirmed in your screenshot)
            auth_el = card.query_selector(".author-name p a")

            # Category - default to मनोरञ्जन since it's the entertainment section
            cat_el = card.query_selector(".cat-name")

            title     = title_el.text_content().strip() if title_el else None
            image_url = img_el.get_attribute("src")     if img_el    else None
            author    = auth_el.text_content().strip()  if auth_el   else None
            category  = cat_el.text_content().strip()   if cat_el    else "मनोरञ्जन"

            entertainment_news.append({
                "title":     title,
                "image_url": image_url,
                "category":  category,
                "author":    author
            })
            print(f"  ✓ {title}")

        # ── Task 2: Cartoon of the Day ───────────────────────────
        print("\nGoing to cartoon page...")
        page.goto("https://ekantipur.com/cartoon")
        page.wait_for_load_state("networkidle")
        page.wait_for_selector(".cartoon-main-wrapper")

        cartoon = {"title": None, "image_url": None, "author": None}

        # Image src from .cartoon-image img (confirmed in your screenshot)
        img_el = page.query_selector(".cartoon-image img")

        # Caption text from .cartoon-description p
        # Your screenshot showed: "गजब छ बा! - अ विन" 
        # Format is: "title - author" so we split on " - "
        desc_paras = page.query_selector_all(".cartoon-description p")

        if img_el:
            cartoon["image_url"] = img_el.get_attribute("src")

        if desc_paras:
            full_text = desc_paras[0].text_content().strip()
            if " - " in full_text:
                parts = full_text.split(" - ", 1)
                cartoon["title"]  = parts[0].strip()
                cartoon["author"] = parts[1].strip()
            else:
                cartoon["title"] = full_text

        print(f"  ✓ Cartoon: {cartoon['title']} by {cartoon['author']}")

        # ── Save to output.json ──────────────────────────────────
        output = {
            "entertainment_news": entertainment_news,
            "cartoon_of_the_day": cartoon
        }

        with open("output.json", "w", encoding="utf-8") as f:
            json.dump(output, f, ensure_ascii=False, indent=2)

        print("\n✅ Scraping done! Check output.json")
        browser.close()

if __name__ == "__main__":
    scrape()