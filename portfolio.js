function openLinkedSource() {
  const target = document.getElementById(location.hash.slice(1));
  const file = target?.closest("details");
  if (file) {
    file.open = true;
    target.scrollIntoView({ block: "center" });
  }
}

openLinkedSource();
window.addEventListener("hashchange", openLinkedSource);
