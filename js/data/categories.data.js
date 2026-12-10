// Category filter buttons for the product toggle.
// Every button sits on the brand bloom (the logo mark). Each category's line
// icon (SVG path data, 48x48 box) is drawn on top of the bloom; "All" has no
// icon, so it is the bloom alone.

// The bloom's pills, in the logo's own units (centred on the inner ring).
window.VANILLA_BLOOM = '<ellipse cx="53.1" cy="-14.2" rx="22.5" ry="10" transform="rotate(-10 53.1 -14.2)"/><ellipse cx="38.9" cy="-38.9" rx="22.5" ry="10" transform="rotate(-50 38.9 -38.9)"/><ellipse cx="14.2" cy="-53.1" rx="22.5" ry="10" transform="rotate(-70 14.2 -53.1)"/><ellipse cx="-14.2" cy="-53.1" rx="22.5" ry="10" transform="rotate(-110 -14.2 -53.1)"/><ellipse cx="-38.9" cy="-38.9" rx="22.5" ry="10" transform="rotate(-130 -38.9 -38.9)"/><ellipse cx="-53.1" cy="-14.2" rx="22.5" ry="10" transform="rotate(-170 -53.1 -14.2)"/><ellipse cx="-53.1" cy="14.2" rx="22.5" ry="10" transform="rotate(-190 -53.1 14.2)"/><ellipse cx="-38.9" cy="38.9" rx="22.5" ry="10" transform="rotate(-230 -38.9 38.9)"/><ellipse cx="-14.2" cy="53.1" rx="22.5" ry="10" transform="rotate(-250 -14.2 53.1)"/><ellipse cx="14.2" cy="53.1" rx="22.5" ry="10" transform="rotate(-290 14.2 53.1)"/><ellipse cx="38.9" cy="38.9" rx="22.5" ry="10" transform="rotate(-310 38.9 38.9)"/><ellipse cx="53.1" cy="14.2" rx="22.5" ry="10" transform="rotate(-350 53.1 14.2)"/><ellipse cx="93.6" cy="-37.8" rx="22.5" ry="10" transform="rotate(-50 93.6 -37.8)"/><ellipse cx="79.6" cy="-62.2" rx="22.5" ry="10" transform="rotate(-10 79.6 -62.2)"/><ellipse cx="14.1" cy="-100" rx="22.5" ry="10" transform="rotate(-110 14.1 -100)"/><ellipse cx="-14.1" cy="-100" rx="22.5" ry="10" transform="rotate(-70 -14.1 -100)"/><ellipse cx="-79.6" cy="-62.2" rx="22.5" ry="10" transform="rotate(-170 -79.6 -62.2)"/><ellipse cx="-93.6" cy="-37.8" rx="22.5" ry="10" transform="rotate(-130 -93.6 -37.8)"/><ellipse cx="-93.6" cy="37.8" rx="22.5" ry="10" transform="rotate(-230 -93.6 37.8)"/><ellipse cx="-79.6" cy="62.2" rx="22.5" ry="10" transform="rotate(-190 -79.6 62.2)"/><ellipse cx="79.6" cy="62.2" rx="22.5" ry="10" transform="rotate(-350 79.6 62.2)"/><ellipse cx="93.6" cy="37.8" rx="22.5" ry="10" transform="rotate(-310 93.6 37.8)"/>';

window.VANILLA_CATEGORIES = [
  { id: "all", label: "All" },
  { id: "pods", label: "Whole Pods", icon: "M19 34c1.5-6 1.5-13-1-19M24 35c1-6 1-14 0-20M29 34c-1.5-6-1.5-13 1-19" },
  { id: "extract", label: "Vanilla Extract", icon: "M22 13h4v5h-4ZM21 18h6l2 4v11a2 2 0 0 1-2 2h-6a2 2 0 0 1-2-2V22ZM19 26h10" },
  { id: "paste", label: "Vanilla Paste", icon: "M18 15h12v4H18ZM17 19h14v13a2 2 0 0 1-2 2H19a2 2 0 0 1-2-2ZM17 25h14" }
];
