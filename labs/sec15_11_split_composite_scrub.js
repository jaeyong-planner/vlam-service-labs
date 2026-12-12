// clients/web_kv/split_composite_scrub.js
// 스피커스(spbk.kr) 방식: WebP 21프레임 Split-Composite(y=455px 받침대 고정) + 관성 보간
const CUT_Y = 455;
const clamp = (v, lo, hi) => Math.max(lo, Math.min(hi, v));

function initSplitCompositeScrub(containerEl, canvasEl, centerUrl, frameUrls) {
  // 접근성: 동작 줄이기(prefers-reduced-motion) 설정 시 정면 center.webp 유지
  if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;

  const ctx = canvasEl.getContext("2d");
  const scrub = { x: 0, t: 0, touchStartX: 0, touchStartY: 0, axis: null, timer: null };

  const loadDecoded = (src) => new Promise((resolve, reject) => {
    const img = new Image();
    img.src = src;
    img.onload = () => (img.decode ? img.decode().then(() => resolve(img)).catch(() => resolve(img)) : resolve(img));
    img.onerror = reject;
  });

  Promise.all([loadDecoded(centerUrl), ...frameUrls.map(loadDecoded)]).then(([baseImg, ...frames]) => {
    containerEl.classList.add("is-scrub"); // 21프레임 디코딩 완료 시점에만 캔버스 전환

    const render = (idx) => {
      ctx.clearRect(0, 0, 1108, 538);
      // 상단(0~455px): 인터랙션 각도 프레임 / 하단(455~538px): center.webp 픽셀 고정
      ctx.drawImage(frames[idx], 0, 0, 1108, CUT_Y, 0, 0, 1108, CUT_Y);
      ctx.drawImage(baseImg, 0, CUT_Y, 1108, 538 - CUT_Y, 0, CUT_Y, 1108, 538 - CUT_Y);
    };

    const tick = () => {
      scrub.x += (scrub.t - scrub.x) * 0.22; // 관성 감쇠 보간
      const idx = clamp(Math.round(((scrub.x + 1) * 0.5) * (frames.length - 1)), 0, frames.length - 1);
      render(idx);
      requestAnimationFrame(tick);
    };

    const updateTarget = (clientX) => {
      const rect = containerEl.getBoundingClientRect();
      // 화면 가로 중앙 80% 구간을 [-1, +1] 전체 각도에 매핑
      scrub.t = clamp(((clientX - rect.left) / Math.max(rect.width, 1) - 0.5) / 0.4, -1, 1);
    };

    containerEl.addEventListener("pointermove", (e) => { if (e.pointerType !== "touch") updateTarget(e.clientX); });
    containerEl.addEventListener("mousemove", (e) => updateTarget(e.clientX));
    containerEl.addEventListener("mouseleave", () => { scrub.t = 0; });
    window.addEventListener("blur", () => { scrub.t = 0; });

    containerEl.addEventListener("touchstart", (e) => {
      clearTimeout(scrub.timer);
      scrub.touchStartX = e.touches[0].clientX;
      scrub.touchStartY = e.touches[0].clientY;
      scrub.axis = null;
    }, { passive: true });

    containerEl.addEventListener("touchmove", (e) => {
      const dx = e.touches[0].clientX - scrub.touchStartX;
      const dy = e.touches[0].clientY - scrub.touchStartY;
      if (!scrub.axis && Math.hypot(dx, dy) >= 8) scrub.axis = Math.abs(dx) >= Math.abs(dy) ? "x" : "y";
      if (scrub.axis === "x") { e.preventDefault(); updateTarget(e.touches[0].clientX); }
    }, { passive: false });

    containerEl.addEventListener("touchend", () => {
      scrub.axis = null;
      scrub.timer = setTimeout(() => { scrub.t = 0; }, 1600); // 1.6초 뒤 정면 자동 복귀
    });

    render(10);
    requestAnimationFrame(tick);
  });
}
