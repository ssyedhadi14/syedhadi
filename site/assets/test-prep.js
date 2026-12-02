/* Created by: Claude | Date: 2026-12-02 | Purpose: click-to-load YouTube players on /pte-tef-preparation-guide | Owner: Syed Hadi */
(function () {
  'use strict';
  document.querySelectorAll('.yt-frame').forEach(function (f) {
    function play() {
      var id = f.getAttribute('data-id'); if (!id || f.querySelector('iframe')) return;
      var i = document.createElement('iframe');
      i.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0';
      i.title = f.getAttribute('data-title') || 'YouTube video';
      i.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share';
      i.setAttribute('allowfullscreen', ''); f.innerHTML = ''; f.appendChild(i);
    }
    f.addEventListener('click', play);
    f.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); play(); } });
  });
})();
