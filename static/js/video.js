// Swaps a video's thumbnail for the YouTube player when it's clicked, so the player only
// downloads for visitors who press play. Without this script the thumbnail links to YouTube.
for (const link of document.querySelectorAll("a[data-video]")) {
  link.addEventListener("click", (event) => {
    if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    const player = document.createElement("iframe");
    const start = link.dataset.start ? `&start=${link.dataset.start}` : "";
    player.src = `https://www.youtube-nocookie.com/embed/${link.dataset.video}?autoplay=1${start}`;
    player.title = link.dataset.title;
    player.allow = "accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share";
    player.allowFullscreen = true;
    player.referrerPolicy = "strict-origin-when-cross-origin";
    link.replaceWith(player);
    player.focus();
  });
}
