# Al-Yarmouk Chemicals website

Static site (plain HTML and CSS, no JavaScript) served from GitHub Pages at the domain in `CNAME`.

## Structure

```
index.html                      Homepage (its industry list is generated)
Sub pages/*.html                Six industry pages (generated, do not edit by hand)
templates/subpage-template.html Template for the industry pages
data/products.json              Products (one entry each, text from the TDS) and industries
scripts/build_pages.py          Builds the industry pages and the homepage list from the data
css/site.css                    All styles, mobile layout at 640px and below
New TDS/                        Technical data sheets (PDF)
images/brand/                   Logo kit (horizontal logo, symbol)
images/hero-lab.jpg             Homepage photo (Unsplash, free license)
favicon.*, icon-*.png, site.webmanifest   Browser and app icons
```

## Changing products

1. Edit `data/products.json`: add or change a product under `products`, and list its code in each industry that sells it.
2. Put its data sheet in `New TDS/` and point `tds_path` at it.
3. Run `python scripts/build_pages.py` from the repo root and commit the regenerated pages.

To change the layout of all industry pages, edit `templates/subpage-template.html` and run the script again.
