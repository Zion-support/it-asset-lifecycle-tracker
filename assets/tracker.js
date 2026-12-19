"use strict";

// The five example rows are native HTML, visible even without JavaScript.
const showSample = document.getElementById("show-sample");
const sampleResults = document.getElementById("sample-results");
const sampleStatus = document.getElementById("sample-status");

if (showSample && sampleResults && sampleStatus && sampleResults.firstElementChild) {
  const sample = sampleResults.firstElementChild.cloneNode(true);
  showSample.hidden = false;
  showSample.addEventListener("click", () => {
    sampleResults.replaceChildren(sample.cloneNode(true));
    sampleStatus.textContent = showSample.dataset.status;
  });
}
