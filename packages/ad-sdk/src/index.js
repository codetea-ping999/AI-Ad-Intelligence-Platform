/**
 * Browser-native ad SDK (ES module, zero dependencies).
 * Contextual only: does not use cookies or identify visitors.
 *
 * @param {{apiBaseUrl: string, placementKey: string, container: HTMLElement}} options
 */
export async function renderAd({ apiBaseUrl, placementKey, container }) {
  const base = new URL(apiBaseUrl);
  if (!["http:", "https:"].includes(base.protocol)) throw new Error("Invalid API URL");
  const endpoint = new URL("/v1/serve", base);
  endpoint.searchParams.set("placement_key", placementKey);

  const response = await fetch(endpoint);
  if (response.status === 204) {
    container.replaceChildren();
    return null;
  }
  if (!response.ok) throw new Error(`Ad request failed: ${response.status}`);
  const ad = await response.json();
  const link = document.createElement("a");
  link.href = new URL(ad.click_url, base).href;
  link.rel = "noopener noreferrer sponsored";
  link.target = "_blank";

  const label = document.createElement("small");
  label.textContent = "広告";
  label.style.display = "block";
  const title = document.createElement("strong");
  title.textContent = ad.creative.headline;
  title.style.display = "block";
  const body = document.createElement("p");
  body.textContent = ad.creative.body;

  link.append(label);
  if (ad.creative.image_url) {
    const imageUrl = new URL(ad.creative.image_url);
    if (["https:", "http:"].includes(imageUrl.protocol)) {
      const image = document.createElement("img");
      image.src = imageUrl.href;
      image.alt = "";
      image.loading = "lazy";
      image.style.maxWidth = "100%";
      link.append(image);
    }
  }
  link.append(title, body);
  container.replaceChildren(link);

  let reported = false;
  let viewTimer;
  const report = async () => {
    if (reported) return;
    reported = true;
    observer?.disconnect();
    try {
      await fetch(new URL(ad.impression_url, base), {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ tracking_token: ad.tracking_token }),
        keepalive: true,
      });
    } catch (error) {
      console.warn("Impression beacon failed", error);
    }
  };
  const observer = typeof IntersectionObserver === "undefined" ? null : new IntersectionObserver((entries) => {
    if (entries.some((entry) => entry.isIntersecting && entry.intersectionRatio >= 0.5)) {
      if (!viewTimer) viewTimer = setTimeout(report, 1000);
    } else {
      clearTimeout(viewTimer);
      viewTimer = undefined;
    }
  }, { threshold: [0, 0.5, 1] });
  if (observer) observer.observe(container);
  else viewTimer = setTimeout(report, 1000);
  return { impressionId: ad.impression_id, disconnect: () => { clearTimeout(viewTimer); observer?.disconnect(); } };
}
