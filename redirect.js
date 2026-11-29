/* Old addresses (/cs/, /news/...) moved: go to the new page and keep the #section. */
(function () {
  var to = document.currentScript.getAttribute('data-to');
  location.replace(to + location.hash);
})();
