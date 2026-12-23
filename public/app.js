document.documentElement.classList.add("js");

const header = document.querySelector(".topbar");
const nav = document.querySelector("#nav");
const menu = document.querySelector(".menu-button");

function setMenu(open) {
  menu.setAttribute("aria-expanded", String(open));
  nav.classList.toggle("open", open);
}

menu.addEventListener("click", () => setMenu(menu.getAttribute("aria-expanded") !== "true"));
nav.addEventListener("click", event => {
  if (event.target.closest("a")) setMenu(false);
});
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && menu.getAttribute("aria-expanded") === "true") {
    setMenu(false);
    menu.focus();
  }
});
function closeOutsideMenu(event) {
  if (nav.classList.contains("open") && !nav.contains(event.target) && !menu.contains(event.target)) {
    setMenu(false);
  }
}
document.addEventListener("click", closeOutsideMenu);
document.addEventListener("focusin", closeOutsideMenu);
window.matchMedia("(max-width: 760px)").addEventListener("change", () => setMenu(false));
window.addEventListener("pageshow", () => setMenu(false));

for (const group of document.querySelectorAll(".switches")) {
  const buttons = group.querySelectorAll("button");
  let displayedButton = group.querySelector('[aria-pressed="true"]');
  let latestSelection;
  function select(button) {
    for (const other of buttons) {
      other.setAttribute("aria-pressed", String(other === button));
    }
  }
  group.addEventListener("click", async event => {
    const button = event.target.closest("button[data-view]");
    if (!button || button.getAttribute("aria-pressed") === "true") return;
    select(button);
    if (button === displayedButton) {
      latestSelection = null;
      return;
    }
    const image = new Image();
    latestSelection = image;
    const stage = document.getElementById(button.getAttribute("aria-controls"));
    const frame = stage.querySelector(".switch-image");
    const view = JSON.parse(button.dataset.view);
    for (const field of ["width", "height", "alt", "sizes", "srcset", "src"]) {
      image.setAttribute(field, view[field]);
    }
    try {
      await image.decode();
    } catch {
      if (image === latestSelection) select(displayedButton);
      return;
    }
    if (image !== latestSelection) return;
    image.classList.add("changed");
    frame.dataset.shape = view.shape;
    frame.replaceChildren(image);
    displayedButton = button;
  });
}

const motion = window.matchMedia("(prefers-reduced-motion: reduce)");

for (const carousel of document.querySelectorAll(".carousel")) {
  const track = carousel.querySelector(".carousel-track");
  const controls = carousel.querySelector(".carousel-controls");
  const [previous, next] = controls.querySelectorAll("button");

  function updateControls() {
    const end = track.scrollWidth - track.clientWidth;
    controls.hidden = end <= 1;
    previous.disabled = track.scrollLeft <= 1;
    next.disabled = track.scrollLeft >= end - 1;
  }
  function move(direction) {
    const [first, second] = track.children;
    if (!second) return;
    const step = second.offsetLeft - first.offsetLeft;
    track.scrollBy({left: direction * step, behavior: motion.matches ? "auto" : "smooth"});
  }
  previous.addEventListener("click", () => move(-1));
  next.addEventListener("click", () => move(1));
  track.addEventListener("keydown", event => {
    if (event.key === "ArrowLeft" || event.key === "ArrowRight") {
      event.preventDefault();
      move(event.key === "ArrowLeft" ? -1 : 1);
    }
  });
  track.addEventListener("scroll", updateControls, {passive: true});
  window.addEventListener("resize", updateControls);
  updateControls();
}

const rig = document.querySelector(".hero-rig");
let pending = false;
function updateScroll() {
  pending = false;
  header.classList.toggle("scrolled", window.scrollY > 8);
  if (!motion.matches && window.scrollY < 1000) {
    rig.style.setProperty("--drift", Math.min(14,window.scrollY * .045) + "px");
  }
}
window.addEventListener("scroll", () => {
  if (!pending) {
    pending = true;
    requestAnimationFrame(updateScroll);
  }
}, {passive:true});
updateScroll();

if ("IntersectionObserver" in window) {
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (entry.isIntersecting) {
        if (!motion.matches) entry.target.classList.add("arriving");
        observer.unobserve(entry.target);
      }
    }
  }, {threshold:.12});
  document.querySelectorAll(".chapter .copy,.wide-head,.feature-grid article,.devices .copy")
    .forEach(element => observer.observe(element));
}
