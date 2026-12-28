/* Every page with charts: a finger that starts on a chart can still scroll the page. */
(function () {
  "use strict";
  function allowScroll(node) {
    for (const child of node.querySelectorAll("*")) {
      if (child.matches(".bk-events, .bk-Canvas, .bk-Figure")) child.style.touchAction = "pan-y";
      if (child.shadowRoot) allowScroll(child.shadowRoot);
    }
  }
  // Charts are drawn a little after the page has loaded.
  for (const delay of [500, 1500, 4000]) setTimeout(() => allowScroll(document), delay);
})();
