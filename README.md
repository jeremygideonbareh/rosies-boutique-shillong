# Rosie's Boutique Shillong — concept demo

Static site (no build step). Run locally:

```
npx http-server . -p 5175 -c-1
```

Live: https://jeremygideonbareh.github.io/rosies-boutique-shillong/

## What this is
A pitch demo for Rosie's Boutique (Rynjah, Shillong). Its **build** — loader, layout system, scroll scenes,
interactions, easing and spacing tokens — is modelled on sondertattoolondon.com. Everything a visitor sees
(name, wordmark, copy, imagery, pattern, colours tuned to the brand) is Rosie's own or made for this demo.
No images, video, logo, icons, copy or code were taken from the reference.

## Section map (reference build → Rosie's)
| Reference | Rosie's |
|---|---|
| Loader: wine screen, card stack deals out, panel wipes up | Same choreography; cards carry Rosie's product cutouts |
| Hero: giant serif wordmark, flash illustrations pop in | "ROSIE'S" wordmark, product cutouts pop in and cycle |
| Green ethos card with corner photos, blur-to-sharp words | Pine card, four lookbook photos, boutique statement |
| "What we're built on" sticky value wheel + corner art | "What we're known for": Curated / Timeless / Tailored / Layered / Personal, corner products swap |
| Giant italic marquee | "New on the rail at Rosie's" |
| Stacked artist cards → tarot fan | Stacked edit cards (Korean Tweed, Soft Knits, Winter Jackets, Full Looks) → tarot fan |
| Style rows with sticky green band | Category rows with sticky pine band + product images |
| "Your Stories, Our Tradition" card deck | "Your Style, Our Rails": deck spreads and flips to reveal pieces |
| Review cards over "Art of Love" | Store-fact note cards over "Made for the Hills" (no testimonials invented) |
| FAQ accordion | FAQ from confirmed facts only |
| Selected work strip gallery + "Book the experience" | Lookbook strips + "Visit the boutique" |
| Green footer, textured giant wordmark, live open status | Pine footer, tweed-filled wordmark, live Shillong open/closed status |
| Cookie pill (bottom-left) | Motion On/Off pill (site sets no cookies) |

## Assets and substitutions
- Product cutouts (`assets/products/`): the shop's own Instagram photos, background removed with rembg (isnet-general-use), alpha cleaned and bottom-cropped. Preview use, credited in the footer.
- Lookbook photos (`assets/img/look-*.webp`): from @rosiesboutique_shillong.
- `pattern-camellia.svg`: original line drawing made for this demo.
- `tex-ruby.webp`: crop of the shop's ruby tweed jacket photo, used as the footer wordmark fill.
- Fonts: Bodoni Moda (self-hosted, OFL) stands in for the reference's display serif; Inter Tight (Google Fonts, OFL) for the grotesk.
- Motion: GSAP 3.13 + ScrollTrigger + CustomEase (`.22,.85,.3,1`, the reference's ease), Lenis 1.1.

## To confirm with the client
- Sunday / holiday hours (site says Mon–Sat 10 AM–8 PM, "to confirm").
- Delivery options and areas (FAQ deliberately says "ask us").
- Whether pieces can be held for try-on.
- Permission to use the Instagram photos on a public site.
