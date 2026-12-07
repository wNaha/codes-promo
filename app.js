// Recherche de codes promo côté navigateur.
// Les données viennent de data/codes.json, qui sera mis à jour
// automatiquement par un robot GitHub (étape 2 du plan).

const form = document.getElementById("search-form");
const input = document.getElementById("q");
const results = document.getElementById("results");
const statusEl = document.getElementById("status");
const datalist = document.getElementById("merchants");

let data = { updated: null, codes: [] };

// "www.Zalando.fr" -> "zalando" ; "Leroy Merlin" -> "leroymerlin"
function normalize(s) {
  return s
    .toLowerCase()
    .normalize("NFD").replace(/[̀-ͯ]/g, "")
    .replace(/^https?:\/\//, "")
    .replace(/^www\./, "")
    .replace(/\.(com|fr|net|org|eu|co\.uk|de|es|it|be)(\/.*)?$/, "")
    .replace(/[^a-z0-9]/g, "");
}

function isValid(code) {
  if (!code.expires) return true;
  return new Date(code.expires + "T23:59:59") >= new Date();
}

function formatDate(iso) {
  return new Date(iso).toLocaleDateString("fr-FR", { day: "numeric", month: "long", year: "numeric" });
}

function render(list, query) {
  results.innerHTML = "";
  if (!query) { statusEl.textContent = ""; return; }
  if (list.length === 0) {
    statusEl.textContent = `Aucun code valide trouvé pour « ${query} » pour le moment.`;
    return;
  }
  statusEl.textContent = `${list.length} code${list.length > 1 ? "s" : ""} trouvé${list.length > 1 ? "s" : ""}`;
  for (const c of list) {
    const li = document.createElement("li");
    li.className = "card";

    const info = document.createElement("div");
    const h2 = document.createElement("h2");
    h2.textContent = `${c.merchant} : ${c.discount}`;
    const meta = document.createElement("p");
    meta.className = "meta";
    meta.textContent = [
      c.description,
      c.expires ? `Expire le ${formatDate(c.expires)}` : "Sans date d'expiration",
    ].filter(Boolean).join(" · ");
    info.append(h2, meta);

    const box = document.createElement("div");
    box.className = "code-box";
    const codeEl = document.createElement("span");
    codeEl.className = "code";
    codeEl.textContent = c.code;
    const btn = document.createElement("button");
    btn.className = "copy";
    btn.type = "button";
    btn.textContent = "Copier";
    btn.addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText(c.code);
        btn.textContent = "Copié !";
        btn.classList.add("done");
        setTimeout(() => { btn.textContent = "Copier"; btn.classList.remove("done"); }, 1500);
      } catch { btn.textContent = "Sélectionnez le code"; }
    });
    box.append(codeEl, btn);
    if (c.link && /^https?:\/\//.test(c.link)) {
      const a = document.createElement("a");
      a.className = "go";
      a.href = c.link;
      a.target = "_blank";
      a.rel = "sponsored nofollow noopener";
      a.textContent = "Voir l'offre";
      box.append(a);
    }
    if (c.terms) li.title = c.terms;

    li.append(info, box);
    results.append(li);
  }
}

function search(query) {
  const q = normalize(query);
  if (!q) return render([], "");
  const matches = data.codes.filter(c =>
    isValid(c) &&
    [c.merchant, c.domain || ""].some(v => normalize(v).includes(q))
  );
  render(matches, query.trim());
  const url = new URL(location);
  url.searchParams.set("q", query.trim());
  history.replaceState(null, "", url);
}

form.addEventListener("submit", e => { e.preventDefault(); search(input.value); });
input.addEventListener("input", () => search(input.value));

fetch("data/codes.json", { cache: "no-cache" })
  .then(r => r.json())
  .then(json => {
    data = json;
    document.getElementById("updated").textContent = data.updated ? formatDate(data.updated) : "–";
    const merchants = [...new Set(data.codes.filter(isValid).map(c => c.merchant))].sort();
    datalist.innerHTML = merchants.map(m => `<option value="${m.replace(/"/g, "&quot;")}">`).join("");
    const initial = new URLSearchParams(location.search).get("q");
    if (initial) { input.value = initial; search(initial); }
  })
  .catch(() => { statusEl.textContent = "Impossible de charger les codes pour le moment."; });
