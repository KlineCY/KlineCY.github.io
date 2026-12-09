"use strict";

if (typeof renderMathInElement === "function") {
  renderMathInElement(document.querySelector("#research-lesson"), {
    delimiters: [
      { left: "$$", right: "$$", display: true },
      { left: "\\(", right: "\\)", display: false },
    ],
    strict: "error",
    throwOnError: true,
  });
}
