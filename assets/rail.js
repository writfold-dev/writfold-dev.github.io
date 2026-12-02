// How it works: the rail starts open so it shows without JavaScript; on a narrow
// screen fold it into its "How it works" button until it is asked for.
(function () {
  var menu = document.querySelector(".rail-menu");
  if (menu && window.matchMedia("(max-width: 860px)").matches) menu.open = false;
})();
