# Price + stock checks, Wed Dec 30 2026 (autopilot, ~07:00 CT)

Headless Playwright page loads (tools-tmp/pc1230/check.py), regular prices only: sale, subscribe and auto-replenish prices aren't used. Bot checks weren't bypassed.

| Short (key) | Product | On screen | Retailer 1 | Retailer 2 | In stock | Verdict |
|---|---|---|---|---|---|---|
| v4b_dv_lamer_olay | La Mer Crème de la Mer 2 oz | $390 | bluemercury.com $390 (JSON-LD 390.00, Add to Bag) | cremedelamer.com: Access Denied headless (not bypassed). Dec 29 note: Nordstrom/brand site matched | Yes | OK (1 retailer today + Dec 29 2nd) |
| v4b_dv_lamer_olay | Olay Regenerist Micro-Sculpting Cream 1.7 oz | not shown (price_ok false) | olay.com $36.65 (Add to cart) | n/a | Yes | OK (no price on screen) |
| v4b_r4_retinal | Medik8 Crystal Retinal 1, 30 ml | $56 | medik8.us: timed out twice headless | Dermstore $56.00 (Add to cart, JSON-LD InStock) | Yes | OK (Dermstore today; medik8.us matched Dec 29) |
| v4b_r4_retinal | The Ordinary Retinal 0.2% Emulsion, 15 ml | $14.90 | theordinary.com $14.90 (InStock) | Ulta URL guess 404 today; Ulta $14.90 on Dec 29 | Yes | OK |
| v4b_s6_niacin_myth | Paula's Choice CLINICAL 20% Niacinamide | $59 | paulaschoice.com $59.00 (a $50.15 promo isn't used) | Dermstore $59 (Dec 28) | Yes | OK |
| v4b_s6_niacin_myth | The Ordinary Niacinamide 5% Emulsion | $14 | theordinary.com $14.00 (InStock) | Ulta $14 (Dec 28) | Yes | OK |
| v4b_s6_niacin_myth | Naturium Niacinamide 12% | not shown (price_ok false) | n/a | n/a | n/a | OK (no price on screen) |
| v4b_s6_vitc_myth | The Ordinary Vitamin C Suspension 23% | $8.10 | theordinary.com $8.10 (InStock) | Ulta list (Dec 29) | Yes | OK |
| v4b_s6_vitc_myth | Timeless 20% Vitamin C + E Ferulic, 1 oz | $27.95 | Vitacost $27.95 (InStock) | timelessha.com: the old URL is a 404 now (page text still shows $27.95) | Yes | OK, but update the brand-site URL in the credits/description |
| v4b_s6_vitc_myth | SkinCeuticals C E Ferulic, 30 ml | $185 | Dermstore $185 (Auto-Replenish $175.75 isn't used) | bluemercury.com $185 (Add to Bag) | Yes | OK |
| v4b_s7_prequel_eye | Prequel AM/PM Modern Eye Cream | $22 | prequelskin.com Shopify .js: Single $22.00 available=true (Value Pack $39) | Target $21.99 (Dec 29; not re-checked, bot check) | Yes | OK. "$1/ml" is 22 ml at $22 |
| v4b_s3_glp1 | Kiehl's 1cc CollaShot Plumping Serum, 1.0 oz | not shown | Ulta $55.00 list (InStock) | n/a | Yes | OK (no price on screen) |

**Newsletter (Weekly Edit Jan 4) prices, checked today:**
| Product | Price | Source | Stock |
|---|---|---|---|
| The Ordinary Niacinamide 10% + Zinc 1%, 30 ml | $6.00 | theordinary.com | In stock |
| Paula's Choice 10% Niacinamide Booster, 20 ml | $53.00 | Dermstore ($45.05 promo isn't used) | In stock |
| The Ordinary Retinol 1% in Squalane, 30 ml | $9.90 | theordinary.com | In stock |
| Paula's Choice CLINICAL 1% Retinol Treatment, 30 ml | $65.00 regular (sale $48.75 isn't used) | paulaschoice.com | In stock |
| The Ordinary Azelaic Acid Suspension 10%, 30 ml | $12.20 | theordinary.com | In stock |
| Paula's Choice 10% Azelaic Acid Booster, 30 ml | $42.00 | paulaschoice.com + Dermstore | In stock |
| Timeless 20% Vitamin C + E Ferulic, 30 ml | $27.95 | Vitacost | In stock |
| SkinCeuticals C E Ferulic, 30 ml | $185 | Dermstore + Bluemercury | In stock |
| Paula's Choice CellularYouth Longevity Serum, 30 ml (S7 candidate) | $72.00 | paulaschoice.com + Dermstore | In stock |

No mismatches and nothing out of stock. Note: timelessha.com moved its product URL (404).
