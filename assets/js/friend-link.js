// The page behind a friend's link, such as /wordzi/c/?K4XZH4H. On an Android phone it goes on
// to the app, or to Google Play without it; anywhere else to the game in the browser.
// The script tag says which app: data-package and data-scheme.
const app = document.currentScript.dataset;
const $ = (id) => document.getElementById(id);
// The code comes first; chat apps may add things like &fbclid=... to a link.
const code = /^\?([0-9A-Za-z]{4,12})(?:&|=?$)/.exec(location.search)?.[1];

if (!code) {
  $("broken").hidden = false;
  $("browser").textContent = "About the game";
} else {
  // Not /c/CODE, which the app would take.
  const browser = `https://api.axonarcade.com/${app.scheme}/c/${code}?web`;
  $("browser").href = browser;
  if (/android/i.test(navigator.userAgent)) {
    const store = encodeURIComponent(`https://play.google.com/store/apps/details?id=${app.package}`);
    $("open").href = `intent://c/${code}#Intent;scheme=${app.scheme};package=${app.package};S.browser_fallback_url=${store};end`;
    $("open").hidden = $("android").hidden = false;
    // By itself only once: whoever comes back here wants the page.
    const key = `opened ${code}`;
    if (!sessionStorage.getItem(key)) {
      sessionStorage.setItem(key, "yes");
      location.href = $("open").href;
    }
  } else {
    location.replace(browser);
  }
}
