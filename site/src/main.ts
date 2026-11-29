import "@fontsource-variable/hanken-grotesk";
import "./style.css";
import gsap from "gsap";
import { ScrollTrigger } from "gsap/ScrollTrigger";
import Lenis from "lenis";
import "./four-screen";
import "./case-device"; // side effects: the custom elements register on import
import { FourScreen } from "./four-screen";
import type { CaseDevice } from "./case-device";

gsap.registerPlugin(ScrollTrigger);
// a phone's address bar shows and hides as you scroll: do not recompute every trigger for it
ScrollTrigger.config({ ignoreMobileResize: true });

const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
const desktop = matchMedia("(min-width: 960px)");
if (reduce) document.documentElement.classList.add("reduce");

// ---- the screen and the case ---------------------------------------------
// The screen element is hidden: only its canvas is used, as the picture on the case's display.
const screen = document.querySelector<FourScreen>("#screen")!;
const device = document.querySelector<CaseDevice>("case-device")!;
device.addEventListener("nowebgl", () => document.documentElement.classList.add("no-webgl"));
device.screen = screen.canvas;
screen.addEventListener("frame", () => device.screenChanged());

// ---- smooth scroll -------------------------------------------------------
if (!reduce) {
  const lenis = new Lenis({ lerp: 0.085, wheelMultiplier: 0.9 });
  lenis.on("scroll", ScrollTrigger.update);
  gsap.ticker.add((t) => lenis.raf(t * 1000));
  gsap.ticker.lagSmoothing(0);
}

// ---- the stage: explode, assemble, turn, power on ------------------------
let powered = false;
function power(on: boolean) {
  if (on === powered) return;
  powered = on;
  if (on) screen.setClip("intro").then(() => screen.play());
}
// after the opening, the screen shows a take being recorded
screen.addEventListener("ended", () => {
  if (powered) screen.setClip("take").then(() => screen.play());
});

if (reduce) {
  device.progress = 1;
  power(true);
} else {
  ScrollTrigger.create({
    trigger: "#stage",
    start: "top top",
    end: "bottom bottom",
    onUpdate: (st) => {
      device.progress = st.progress;
      power(st.progress > 0.8);
    },
  });
  // the words of the stage, placed on the same 0..1 as the case
  const tl = gsap.timeline({ scrollTrigger: { trigger: "#stage", start: "top top", end: "bottom bottom", scrub: true } });
  tl.to(".hero-copy", { autoAlpha: 0, y: -24, duration: 0.07, ease: "power1.in" }, 0.03)
    .fromTo(".note-device", { autoAlpha: 0, y: 24 }, { autoAlpha: 1, y: 0, duration: 0.06 }, 0.3)
    .to(".note-device", { autoAlpha: 0, y: -24, duration: 0.06 }, 0.62)
    .fromTo(".note-on", { autoAlpha: 0, y: 16 }, { autoAlpha: 1, y: 0, duration: 0.05 }, 0.84)
    .to(".note-on", { autoAlpha: 0, duration: 0.04 }, 0.95)
    .set({}, {}, 1);
}

// ---- the text: the case moves aside (desktop) or gives way (phone) -------
ScrollTrigger.create({
  trigger: "#read",
  start: "top bottom",
  end: "top 20%",
  onUpdate: (st) => {
    if (desktop.matches) {
      device.shift = st.progress;
      device.style.opacity = "1";
    } else {
      device.shift = 0;
      device.style.opacity = String(1 - st.progress);
    }
  },
});

// the clips: decode them once the case is in, while the browser is idle
const idle = (f: () => void) =>
  ((window as any).requestIdleCallback ? (window as any).requestIdleCallback(f, { timeout: 2000 }) : setTimeout(f, 200));
device.ready.then(() => idle(() => FourScreen.preload(["intro", "take"]).catch(() => {})));
desktop.addEventListener("change", () => ScrollTrigger.refresh());
