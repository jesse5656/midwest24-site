(() => {
  const form = document.querySelector("#sleep-calculator");
  const result = document.querySelector("#sleep-result");
  if (!form || !result) return;

  const ranges = {
    infant: { label: "4–12 months", min: 12, max: 16 },
    toddler: { label: "1–2 years", min: 11, max: 14 },
    preschool: { label: "3–5 years", min: 10, max: 13 },
    child: { label: "6–12 years", min: 9, max: 12 },
    teen: { label: "13–18 years", min: 8, max: 10 },
    adult: { label: "Adult", min: 7, max: 9 },
  };

  const formatTime = (minutes) => {
    const normalized = (minutes + 24 * 60) % (24 * 60);
    const hour = Math.floor(normalized / 60);
    const minute = normalized % 60;
    const suffix = hour >= 12 ? "PM" : "AM";
    const twelveHour = hour % 12 || 12;
    return `${twelveHour}:${String(minute).padStart(2, "0")} ${suffix}`;
  };

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const range = ranges[form.age.value];
    const [hour, minute] = form.wake.value.split(":").map(Number);
    const wakeMinutes = hour * 60 + minute;
    const earliest = formatTime(wakeMinutes - range.max * 60);
    const latest = formatTime(wakeMinutes - range.min * 60);
    result.textContent = `For ${range.label}, an educational starting range is ${earliest}–${latest}. Adjust for your routine and talk with a clinician about persistent sleep problems.`;
  });
})();
