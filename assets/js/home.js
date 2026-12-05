/* ==========================================================================
   Zar Industrial Group — Homepage Interactions
   1. Hero Navy Icon Rail -> live Popover sync (hover, click, keyboard focus)
   2. Circular Spotlight Carousel -> RTL-safe prev/next scroll controls
   3. Diagonal Subsidiaries Accordion -> tap/keyboard active state support
   ========================================================================== */

(() => {
  "use strict";

  /* ---- 1. Hero Rail Popover ---- */
  const railBtns = document.querySelectorAll("[data-hero-rail-btn]");
  const popoverEyebrow = document.querySelector("[data-popover-eyebrow]");
  const popoverTitle = document.querySelector("[data-popover-title]");
  const popoverText = document.querySelector("[data-popover-text]");
  const popoverLink = document.querySelector("[data-popover-link]");

  function activateRailItem(btn) {
    railBtns.forEach((item) => {
      const isTarget = item === btn;
      item.classList.toggle("is-active", isTarget);
      item.setAttribute("aria-pressed", String(isTarget));
    });

    if (popoverEyebrow) popoverEyebrow.textContent = btn.dataset.eyebrow || "";
    if (popoverTitle) popoverTitle.textContent = btn.dataset.title || "";
    if (popoverText) popoverText.textContent = btn.dataset.text || "";
    if (popoverLink && btn.dataset.href) {
      popoverLink.setAttribute("href", btn.dataset.href);
      popoverLink.textContent = btn.dataset.cta || "مشاهده بیشتر";
    }
  }

  railBtns.forEach((btn) => {
    btn.addEventListener("mouseenter", () => activateRailItem(btn));
    btn.addEventListener("focus", () => activateRailItem(btn));
    btn.addEventListener("click", () => activateRailItem(btn));
  });

  /* ---- 2. Circular Spotlight Carousel ---- */
  const carousel = document.querySelector("[data-carousel]");
  if (carousel) {
    const track = carousel.querySelector("[data-carousel-track]");
    const prevBtn = carousel.querySelector("[data-carousel-prev]");
    const nextBtn = carousel.querySelector("[data-carousel-next]");

    function scrollCarousel(direction) {
      if (!track) return;
      const step = Math.max(220, Math.floor(track.clientWidth * 0.65));
      // In RTL flex containers, negative scrollLeft moves forward (leftward)
      track.scrollBy({
        left: direction * step,
        behavior: "smooth",
      });
    }

    if (prevBtn) prevBtn.addEventListener("click", () => scrollCarousel(1));
    if (nextBtn) nextBtn.addEventListener("click", () => scrollCarousel(-1));
  }

  /* ---- 3. Diagonal Accordion Default & Focus State ---- */
  const slantPanels = document.querySelectorAll("[data-slant-panel]");
  if (slantPanels.length) {
    // Keep the first panel gently active until the pointer enters another panel
    slantPanels[0].classList.add("is-expanded");

    slantPanels.forEach((panel) => {
      const setExpanded = () => {
        slantPanels.forEach((p) => p.classList.remove("is-expanded"));
        panel.classList.add("is-expanded");
      };
      panel.addEventListener("mouseenter", setExpanded);
      panel.addEventListener("focus", setExpanded);
    });
  }
})();