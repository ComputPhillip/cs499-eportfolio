"use strict";

const demo = document.querySelector(".board-demo");
if (demo) {
  const frames = Array.from(demo.querySelectorAll(".frame"));
  const back = demo.querySelector('[data-step="-1"]');
  const next = demo.querySelector('[data-step="1"]');
  let current = 0;
  demo.querySelector(".controls").hidden = false;
  function display(index) {
    frames[current].hidden = true;
    current = index;
    frames[current].hidden = false;
    back.disabled = current === 0;
    next.textContent = current === frames.length - 1 ? "Start again" : "Next jump";
  }
  back.addEventListener("click", () => display(Math.max(0, current - 1)));
  next.addEventListener("click", () => display((current + 1) % frames.length));
}

function showLinkedFile() {
  const target = document.getElementById(location.hash.slice(1));
  if (target && target.tagName === "DETAILS") {
    target.open = true;
    target.scrollIntoView();
  }
}
showLinkedFile();
window.addEventListener("hashchange", showLinkedFile);
