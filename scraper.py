from playwright.sync_api import sync_playwright
import json


def scrape_cartoon_of_the_day(page):
    try:
        page.wait_for_selector(".cartoon-slider .swiper-slide", timeout=5000)

        slide = page.query_selector(".cartoon-slider .swiper-slide")

        if not slide:
            return {"title": None, "image_url": None, "author": None}

        img = slide.query_selector("img")

        title = img.get_attribute("alt") if img else None
        image_url = (
            img.get_attribute("data-src")
            or img.get_attribute("src")
        ) if img else None

        return {
            "title": title.strip() if title else None,
            "image_url": image_url,
            "author": None
        }

    except Exception as e:
        print("Cartoon error:", e)
        return {"title": None, "image_url": None, "author": None}


def scrape_ekantipur():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        page = browser.new_page()

        page.goto("https://ekantipur.com")
        page.wait_for_load_state("domcontentloaded")

        # CARTOON FIRST
        cartoon_of_the_day = scrape_cartoon_of_the_day(page)

        # ENTERTAINMENT PAGE
        page.get_by_text("मनोरञ्जन").first.click()
        page.wait_for_load_state("networkidle")

        # ✅ THIS MUST EXIST BEFORE LOOP
        articles = page.locator(".category")

        results = []
        seen_titles = set()

        for i in range(articles.count()):
            item = articles.nth(i)

            title_el = item.locator("h2 a").first
            author_el = item.locator(".author-name a").first
            img_el = item.locator("img").first

            title = title_el.text_content() if title_el.count() else None
            if title:
                title = title.strip()

            if not title or title in seen_titles:
                continue

            seen_titles.add(title)

            author = author_el.text_content() if author_el.count() else None
            if author:
                author = author.strip()

            img_url = None
            if img_el.count():
                img_url = (
                    img_el.get_attribute("data-src")
                    or img_el.get_attribute("src")
                )

            results.append({
                "title": title,
                "author": author,
                "image_url": img_url,
                "category": "मनोरञ्जन"
            })

            if len(results) == 5:
                break

        browser.close()

        return {
            "entertainment_news": results,
            "cartoon_of_the_day": cartoon_of_the_day
        }


if __name__ == "__main__":
    data = scrape_ekantipur()

    print(json.dumps(data, indent=2, ensure_ascii=False))

    with open("output.json", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)