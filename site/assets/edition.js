(() => {
  document.documentElement.classList.add("enhanced");
  const $ = (s) => document.querySelector(s),
    all = (s) => document.querySelectorAll(s);
  function clock() {
    const time = new Intl.DateTimeFormat("en-US", {
      timeZone: "America/New_York",
      hour: "numeric",
      minute: "2-digit",
    }).format(new Date());
    $("#clock").textContent = time;
    const [h, m] = time.match(/\d+/g).map(Number);
    $("#hour").setAttribute(
      "transform",
      "rotate(" + (30 * h + m / 2) + " 10 10)",
    );
    $("#minute").setAttribute("transform", "rotate(" + 6 * m + " 10 10)");
  }
  clock();
  setInterval(clock, 15000);
  const menu = $("#menu");
  function toggleMenu(open) {
    menu.setAttribute("aria-expanded", String(open));
    $("#sections").classList.toggle("expanded", open);
    $("#menu span").textContent = open ? "−" : "+";
  }
  menu.onclick = () =>
    toggleMenu(menu.getAttribute("aria-expanded") !== "true");
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && menu.getAttribute("aria-expanded") === "true") {
      toggleMenu(false);
      menu.focus();
    }
  });
  document.addEventListener("click", (e) => {
    if (!e.target.closest(".mast")) toggleMenu(false);
  });
  if ($("#search-notes")) {
    const box = $("#search-notes"),
      items = all(".archive ul>li"),
      amount = $("#found");
    function filterList() {
      let num = 0;
      const terms = box.value.toLowerCase().trim().split(/\s+/);
      for (const li of items) {
        const text = (li.textContent + " " + li.dataset.find).toLowerCase();
        li.hidden = !terms.every((q) => text.includes(q));
        if (!li.hidden) num++;
      }
      amount.textContent = num + " " + (num === 1 ? "essay" : "essays");
      $("#clear").hidden = !box.value;
      $("#empty").hidden = Boolean(num);
    }
    box.addEventListener("input", filterList);
    $("#clear").onclick = () => {
      box.value = "";
      filterList();
      box.focus();
    };
    filterList();
  }
  if ($(".contents")) {
    const anchors = [...all(".contents a")];
    let previous = -1;
    const hs = anchors.map((a) =>
      document.getElementById(decodeURIComponent(a.hash.slice(1))),
    );
    function progress() {
      let idx = -1;
      hs.forEach((h, i) => {
        if (h && h.getBoundingClientRect().top < 125) idx = i;
      });
      if (idx !== previous) {
        if (previous >= 0) anchors[previous].removeAttribute("aria-current");
        if (idx >= 0) anchors[idx].setAttribute("aria-current", "location");
        previous = idx;
      }
      $(".meter").style.transform =
        "scaleX(" +
        Math.min(
          1,
          window.scrollY /
            Math.max(1, document.body.scrollHeight - innerHeight),
        ) +
        ")";
    }
    window.addEventListener("scroll", progress, { passive: true });
    window.addEventListener("resize", progress);
    progress();
  }

  if ($("#intro")) {
    const stages = [
      [
        "Patitas",
        "Here’s a line from my Milo essay. Patitas reads the two hash marks and remembers that this is a second-level heading.",
        "## The surfaces drifted once",
      ],
      [
        "Furatena",
        "Furatena keeps that heading with the page it belongs to. Search can point to a section of the essay instead of sending you to the top.",
        "#the-surfaces-drifted-once",
      ],
      [
        "Kida",
        "Kida puts the article into the page layout. The heading keeps its ID in the finished HTML. Try the link to see where it lands.",
        '<h2 id="the-surfaces-drifted-once">',
      ],
    ];
    function selectStage(i) {
      $("#layerTitle").textContent = stages[i][0];
      $("#layerText").textContent = stages[i][1];
      $("#exampleLine").textContent = stages[i][2];
      $("#jump").hidden = i !== 2;
      all("[data-step]").forEach((b) =>
        b.setAttribute("aria-pressed", Number(b.dataset.step) === i),
      );
    }
    all("[data-step]").forEach(
      (b) => (b.onclick = () => selectStage(Number(b.dataset.step))),
    );
    function trace(open) {
      if (open) {
        $("#intro").style.setProperty(
          "--normal",
          $("#intro .hero").offsetHeight + "px",
        );
        selectStage(0);
      }
      $("#intro").classList.toggle("open", open);
      $("#explore").setAttribute("aria-expanded", open);
      $(open ? "#back" : "#explore").focus({ preventScroll: true });
      if (!open && location.hash === "#tools")
        history.replaceState(null, "", location.pathname + location.search);
      if ($("#intro").getBoundingClientRect().top < -35)
        $("#intro").scrollIntoView({ block: "start" });
    }
    function showTools() {
      if (location.hash === "#tools") {
        trace(true);
        selectStage(1);
      }
    }
    window.addEventListener("hashchange", showTools);
    showTools();
    $("#explore").onclick = () => trace(true);
    $("#back").onclick = () => trace(false);
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && $("#intro").classList.contains("open"))
        trace(false);
    });

    const buttons = all("[data-lab]");
    const panels = all("[data-sample]");
    buttons.forEach((button, index) => {
      button.onclick = () => {
        buttons.forEach((other, i) =>
          other.setAttribute("aria-pressed", i === index),
        );
        panels.forEach((panel, i) => (panel.hidden = i !== index));
      };
    });
    panels.forEach((panel) => {
      const edit = panel.querySelector(".edit");
      edit.onclick = () => {
        panel
          .querySelectorAll("[data-state]")
          .forEach((span) => (span.hidden = !span.hidden));
      };
    });
  }
})();
